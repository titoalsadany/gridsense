"""Load categories from SimBench profile names (no GRIDFORM needed)."""
import warnings

import pandapower as pp

warnings.filterwarnings("ignore")

from gridsense import topology  # noqa: E402


def test_chargers_are_not_heat_pumps():
    """HLS (home charging) and APLS are `charger`; only Air/Soil are `heat_pump`."""
    net = pp.create_empty_network()
    bus = pp.create_bus(net, vn_kv=0.4)
    profiles = ["H0-A", "G1-C", "HLS_A_3.7", "APLS_A_11.0", "Air_Parallel_1", "Soil_Alternative_1", "lv_rural1"]
    for p in profiles:
        pp.create_load(net, bus, p_mw=0.001, profile=p)
    assert list(topology.load_category(net)) == [
        "household", "commercial", "charger", "charger", "heat_pump", "heat_pump", "other"]
