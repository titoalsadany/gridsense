"""Fast quarter-hour power flow for a whole year, checked against pandapower.

pandapower's Newton-Raphson takes about 20 ms per step without numba, so a year (35,136 steps)
takes about 13 minutes per scenario. Low-voltage grids here have one slack bus and constant-power
loads, so the fixed-point Z-bus iteration converges quickly and can run all time steps at once:

    V_n = Y_nn^-1 ( conj(S_n / V_n) - Y_ns V_s )

The admittance matrices come from pandapower itself (same line, cable and transformer models).
`validate` re-solves sampled steps with pandapower and returns the largest differences; a run whose
difference exceeds the tolerance, or a step that did not converge, is reported, never hidden.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandapower as pp
from scipy.linalg import lu_factor, lu_solve

SQRT3 = np.sqrt(3.0)


@dataclass
class Result:
    vm_pu: np.ndarray            # (n_bus, T) voltage magnitude per pandapower bus
    line_loading: np.ndarray     # (n_line, T) percent
    trafo_loading: np.ndarray    # (n_trafo, T) percent
    trafo_p_mw: np.ndarray       # (n_trafo, T) active power at the HV side (positive = from MV into LV grid)
    trafo_q_mvar: np.ndarray     # (n_trafo, T) reactive power at the HV side, same sign convention as trafo_p_mw
    converged: np.ndarray        # (T,) bool
    iterations: int


class FastPowerFlow:
    def __init__(self, net: pp.pandapowerNet):
        self.net = net
        pp.runpp(net, numba=False)
        ppc = net._ppc
        internal = ppc["internal"]
        n_ppc = ppc["bus"].shape[0]
        if internal["Ybus"].shape[0] != n_ppc:
            raise ValueError("network has out-of-service buses; GridSense v0.1 expects a fully energised grid")
        self.base_mva = float(ppc["baseMVA"])
        ybus = internal["Ybus"].toarray()
        self.yf = internal["Yf"].toarray()
        self.yt = internal["Yt"].toarray()
        ref = internal["ref"]
        if len(ref) != 1:
            raise ValueError("expected exactly one slack bus")
        self.s = int(ref[0])
        self.n = np.array([i for i in range(n_ppc) if i != self.s])
        self.y_ns = ybus[np.ix_(self.n, [self.s])]
        self.lu = lu_factor(ybus[np.ix_(self.n, self.n)])
        lookup = net._pd2ppc_lookups["bus"]
        self.bus_idx = lookup[net.bus.index.values]
        self.load_bus = lookup[net.load.bus.values]
        self.sgen_bus = lookup[net.sgen.bus.values] if len(net.sgen) else np.zeros(0, int)
        self.vs = complex(net.ext_grid.vm_pu.iloc[0])
        self.vn_kv = ppc["bus"][:, 9]
        line = net._pd2ppc_lookups["branch"].get("line")
        self.line_br = np.arange(*line) if line else np.zeros(0, int)
        trafo = net._pd2ppc_lookups["branch"].get("trafo")
        self.trafo_br = np.arange(*trafo) if trafo else np.zeros(0, int)
        self.fbus = ppc["branch"][:, 0].real.astype(int)
        self.tbus = ppc["branch"][:, 1].real.astype(int)
        self.line_imax = (net.line.max_i_ka * net.line.df * net.line.parallel).values
        self.trafo_sn = (net.trafo.sn_mva * net.trafo.parallel).values

    def injections(self, load_p, load_q, sgen_p):
        """Complex injection per ppc bus (pu, generation positive), shape (n_bus, T)."""
        t = load_p.shape[1]
        s = np.zeros((len(self.vn_kv), t), complex)
        np.add.at(s, self.load_bus, -(load_p + 1j * load_q))
        if len(self.sgen_bus):
            np.add.at(s, self.sgen_bus, sgen_p)
        return s / self.base_mva

    def run(self, load_p, load_q, sgen_p, vs_pu=None, tol=1e-9, max_iter=60) -> Result:
        sbus = self.injections(load_p, load_q, sgen_p)
        t = sbus.shape[1]
        vs = np.full(t, self.vs, complex) if vs_pu is None else np.asarray(vs_pu, complex)
        v = np.ones((len(self.vn_kv), t), complex) * vs
        sn = sbus[self.n]
        rhs_slack = self.y_ns @ vs[None, :]
        it = 0
        for it in range(1, max_iter + 1):
            vn_new = lu_solve(self.lu, np.conj(sn / v[self.n]) - rhs_slack)
            change = np.abs(vn_new - v[self.n]).max(axis=0)
            v[self.n] = vn_new
            if change.max() < tol:
                break
        converged = change < tol
        v[self.s] = vs
        return self._outputs(v, converged, it)

    def _outputs(self, v, converged, iterations):
        i_f = self.yf @ v
        i_t = self.yt @ v
        base_i = lambda bus: self.base_mva / (SQRT3 * self.vn_kv[bus])  # kA per pu
        lb = self.line_br
        line_ka = np.maximum(np.abs(i_f[lb]) * base_i(self.fbus[lb])[:, None],
                             np.abs(i_t[lb]) * base_i(self.tbus[lb])[:, None])
        line_loading = line_ka / self.line_imax[:, None] * 100
        tb = self.trafo_br
        s_f = v[self.fbus[tb]] * np.conj(i_f[tb]) * self.base_mva
        s_t = v[self.tbus[tb]] * np.conj(i_t[tb]) * self.base_mva
        i_hv = np.abs(i_f[tb]) * base_i(self.fbus[tb])[:, None]
        i_lv = np.abs(i_t[tb]) * base_i(self.tbus[tb])[:, None]
        rated_hv = self.trafo_sn / (SQRT3 * self.vn_kv[self.fbus[tb]])
        rated_lv = self.trafo_sn / (SQRT3 * self.vn_kv[self.tbus[tb]])
        trafo_loading = np.maximum(i_hv / rated_hv[:, None], i_lv / rated_lv[:, None]) * 100
        del s_t
        return Result(np.abs(v[self.bus_idx]), line_loading, trafo_loading, s_f.real, s_f.imag, converged, iterations)


def validate(fpf: FastPowerFlow, load_p, load_q, sgen_p, steps) -> dict:
    """Re-solve the given steps with pandapower Newton-Raphson; return the largest differences."""
    net = fpf.net
    fast = fpf.run(load_p[:, steps], load_q[:, steps], sgen_p[:, steps])
    dv, dl, dt, failed = 0.0, 0.0, 0.0, 0
    for k, step in enumerate(steps):
        net.load["p_mw"] = load_p[:, step]
        net.load["q_mvar"] = load_q[:, step]
        if len(net.sgen):
            net.sgen["p_mw"] = sgen_p[:, step]
        try:
            pp.runpp(net, numba=False)
        except pp.LoadflowNotConverged:
            failed += 1
            continue
        dv = max(dv, np.abs(net.res_bus.vm_pu.values - fast.vm_pu[:, k]).max())
        dl = max(dl, np.abs(net.res_line.loading_percent.values - fast.line_loading[:, k]).max())
        dt = max(dt, np.abs(net.res_trafo.loading_percent.values - fast.trafo_loading[:, k]).max())
    return {"steps_checked": len(steps), "pandapower_failed": failed, "fast_not_converged": int((~fast.converged).sum()),
            "max_abs_diff_vm_pu": dv, "max_abs_diff_line_loading_pct": dl, "max_abs_diff_trafo_loading_pct": dt}
