import warnings

import numpy as np
import pytest

warnings.filterwarnings("ignore")

from conftest import requires_gridform  # noqa: E402
from gridsense import bridge, powerflow, study, topology  # noqa: E402

pytestmark = requires_gridform


@pytest.fixture(scope="module")
def rural3():
    return bridge.load("rural3_2034")


@requires_gridform
def test_trafo_q_matches_pandapower(rural3):
    import pandapower as pp
    fpf = powerflow.FastPowerFlow(rural3.net)
    steps = [0, 4000, 17000, 30000, 35000]
    res = fpf.run(rural3.load_p[:, steps], rural3.load_q[:, steps], rural3.sgen_p[:, steps])
    net = rural3.net
    for k, step in enumerate(steps):
        net.load["p_mw"] = rural3.load_p[:, step]
        net.load["q_mvar"] = rural3.load_q[:, step]
        net.sgen["p_mw"] = rural3.sgen_p[:, step]
        pp.runpp(net, numba=False)
        assert abs(res.trafo_q_mvar[0, k] - net.res_trafo.q_hv_mvar.values[0]) < 1e-6


@requires_gridform
@pytest.mark.parametrize("network_id,n_feeders", [("urban6", 7), ("rural3", 9)])
def test_every_lv_bus_in_one_feeder(network_id, n_feeders):
    net = bridge.load(network_id).net
    feeder = topology.feeder_of_bus(net)
    assert list(feeder.index) == list(net.bus.index)
    trafo_lv = int(net.trafo.lv_bus.iloc[0])
    lv_buses = net.bus.index[net.bus.vn_kv < 1.0]
    for b in lv_buses:
        if b == trafo_lv:
            assert feeder[b] == -1
        else:
            assert feeder[b] >= 0, f"bus {b} not in a feeder"
    assert (feeder[net.bus.index[net.bus.vn_kv >= 1.0]] == -1).all()
    # Feeder count == in-service lines touching the busbar (the brief said 5 and 7; measured 7 and 9).
    at_busbar = ((net.line.from_bus == trafo_lv) | (net.line.to_bus == trafo_lv)) & net.line.in_service
    assert at_busbar.sum() == n_feeders
    assert feeder.max() + 1 == n_feeders
    assert sorted(set(feeder[feeder >= 0])) == list(range(n_feeders))


@requires_gridform
def test_load_categories(rural3):
    cat = topology.load_category(rural3.net)
    assert list(cat.index) == list(rural3.net.load.index)
    assert set(cat) <= {"household", "commercial", "charger", "heat_pump", "other"}
    assert (cat == "household").sum() == 113
    assert (cat == "charger").sum() == 17      # 14 HLS + 3 APLS (docs/data_card_simbench.md)
    assert (cat == "heat_pump").sum() == 18    # 14 Air + 4 Soil
    prof = rural3.net.load.profile
    assert (cat[prof.str.startswith("H0")] == "household").all()


@requires_gridform
def test_pv_load_map_matches_v01(rural3):
    sgen_idx, load_row = topology.pv_load_map(rural3.net)
    assert len(sgen_idx) == len(load_row) == len(rural3.net.sgen)
    out = np.zeros_like(rural3.load_p)
    for k, row in enumerate(load_row):
        if row >= 0:
            out[row] += rural3.sgen_p[k]
    assert np.array_equal(out, study._sgen_per_load(rural3))
