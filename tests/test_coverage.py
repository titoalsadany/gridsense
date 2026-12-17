import io
import zipfile
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import mean_pinball_loss
from gridsense import coverage
from gridsense.coverage import (fixed7, rolling, aci, mondrian, known, scores, pick,
                                uncalibrated, load, SITES)
from gridsense.independent_validation import eligible, evaluate
from gridsense.hybrid import Q, H


def series(n=40, seed=0):
    rng = np.random.default_rng(seed)
    return np.zeros(n), rng.normal(0, 1, n), np.arange(100, 100 + n), rng.normal(0, 1, 20)


def test_no_residual_is_used_before_it_is_known():
    p, y, k, r_cal = series()
    spiked = y.copy()
    spiked[5] = 100.0  # residual of origin k[5] is known only from k[5] + H + 1
    methods = [lambda v: rolling(p, v, k, r_cal, N=10),
               lambda v: aci(p, v, k, r_cal, N=10, gamma=0.01),
               lambda v: mondrian(p, v, k, r_cal, N=10, block=np.zeros(len(k), int),
                                  block_cal=np.zeros(len(r_cal), int))[0]]
    for method in methods:
        a, b = method(y), method(spiked)
        early = k <= k[5] + H
        np.testing.assert_array_equal(a[early], b[early])
        assert b[k == k[5] + H + 1][0] > a[k == k[5] + H + 1][0]


def test_known_counts_respect_gaps():
    k = np.array([0, 1, 2, 10, 11, 20])
    np.testing.assert_array_equal(known(k, 4), [0, 0, 0, 3, 3, 5])


def test_rolling_with_large_window_is_quantile_of_everything_known():
    p, y, k, r_cal = series()
    got = rolling(p, y, k, r_cal, N=10_000)
    m = known(k, H)
    want = [np.quantile(np.r_[r_cal, (y - p)[:j]], Q, method='higher') for j in m]
    np.testing.assert_allclose(got, p + np.array(want))


def test_fixed7_adds_the_higher_098_quantile_of_calibration_residuals():
    r_cal = np.arange(1.0, 101.0)  # 'higher' 0.98 quantile: index ceil(0.98 * 99) = 98 -> value 99
    np.testing.assert_array_equal(fixed7(np.array([10.0, -5.0]), r_cal), [109.0, 94.0])


def test_aci_with_zero_gamma_equals_rolling():
    p, y, k, r_cal = series(n=200, seed=3)
    for N in (10, 50, 10_000):
        np.testing.assert_array_equal(aci(p, y, k, r_cal, N=N, gamma=0.0), rolling(p, y, k, r_cal, N=N))


def test_aci_gamma_raises_bound_after_a_miss():
    p, y, k, _ = series()
    r_cal = np.random.default_rng(4).normal(0, 1, 120)
    y = np.full(len(k), -10.0)
    y[0] = 100.0  # a miss at origin k[0], known from k[0] + H + 1
    plain = rolling(p, y, k, r_cal, N=100)
    adapt = aci(p, y, k, r_cal, N=100, gamma=0.5)
    first = k <= k[0] + H
    np.testing.assert_array_equal(adapt[first], plain[first])
    after = k == k[0] + H + 1
    # alpha = 0.02 + 0.5 (0.02 - 1) < 0, level clipped to 1: the window maximum
    window = np.r_[r_cal, (y - p)[:1]][-100:]
    assert adapt[after][0] == p[after][0] + window.max()
    assert adapt[after][0] > plain[after][0]


def test_mondrian_blocks_use_only_their_own_residuals():
    rng = np.random.default_rng(1)
    k = np.arange(200, 240)
    p, y = np.zeros(40), rng.normal(0, 1, 40)
    r_cal = rng.normal(0, 1, 40)
    block, block_cal = k % 4, np.arange(40) % 4
    a, _ = mondrian(p, y, k, r_cal, N=1000, block=block, block_cal=block_cal)
    r2, y2 = r_cal.copy(), y.copy()
    r2[block_cal == 1] += 50
    y2[block == 1] += 50
    b, _ = mondrian(p, y2, k, r2, N=1000, block=block, block_cal=block_cal)
    np.testing.assert_array_equal(a[block != 1], b[block != 1])
    assert (b[block == 1] > a[block == 1]).all()


def test_mondrian_uses_the_last_n_residuals_of_the_own_block():
    rng = np.random.default_rng(5)
    k = np.arange(500, 520)
    p, y = np.zeros(20), rng.normal(0, 1, 20)
    r_cal = rng.normal(0, 1, 60)
    block, block_cal = k % 3, np.arange(60) % 3
    N = 4
    got, fallback = mondrian(p, y, k, r_cal, N=N, block=block, block_cal=block_cal)
    r, b, m = np.r_[r_cal, y - p], np.r_[block_cal, block], known(k, H)
    for i, j in enumerate(m):
        own = r[:60 + j][b[:60 + j] == block[i]]
        assert len(own) > N  # other blocks are interleaved, so a shared window would hold fewer own residuals
        assert got[i] == p[i] + np.quantile(own[-N:], Q, method='higher')
    assert fallback == 0


def test_scores_match_part1_definitions():
    rng = np.random.default_rng(2)
    y, p = rng.normal(5, 1, 50), rng.normal(4, 1, 50)
    bound = p + 1.5
    s = scores(y, bound, p)
    assert s['coverage'] == (y <= bound).mean()
    np.testing.assert_allclose(s['scaled_loss'], 100 * mean_pinball_loss(y, bound, alpha=Q) / np.abs(y).mean())
    np.testing.assert_allclose(s['mean_adjustment_kw'], 1.5)
    np.testing.assert_allclose(s['mean_adjustment_scaled'], 150 / np.abs(y).mean())


def test_pick_rule():
    rows = pd.DataFrame(dict(N=[672, 1344, 2688], coverage=[0.985, 0.99, 0.97], scaled_loss=[10.0, 9.0, 8.0]))
    assert pick(rows).N == 1344
    rows.coverage = [0.97, 0.975, 0.96]
    assert pick(rows).N == 1344


def summary_rows(spec):
    rows = []
    for model, method, N, gamma, cov, loss in spec:
        rows.append(dict(model=model, method=method, N=N, gamma=gamma, coverage=cov, scaled_loss=loss,
                         coverage_low=0, coverage_high=0, coverage_worst=0, below97=0, loss_diff=0,
                         loss_diff_low=0, loss_diff_high=0, loss_diff_pct=0, mean_adjustment_kw=0,
                         mean_adjustment_scaled=0, bound_change_kw=0, bound_change_scaled=0, miss_kw=0,
                         miss_streak_mean=0, miss_streak_max=0, saturated=0, feeders=1, periods=1))
    return pd.DataFrame(rows)


def test_choose_follows_the_hybrid_not_the_tree():
    rows = [('hybrid', 'fixed7', None, None, 0.95, 10.0), ('tree', 'fixed7', None, None, 0.99, 1.0)]
    for N in (672, 1344):
        hy_cov, tr_cov = (0.97, 0.99) if N == 672 else (0.96, 0.995)
        rows += [('hybrid', 'rolling', N, None, hy_cov, 5.0), ('tree', 'rolling', N, None, tr_cov, 1.0),
                 ('hybrid', 'mondrian', N, None, 0.9, 5.0)]
        rows += [('hybrid', 'aci', N, g, 0.9 + g, 5.0) for g in (0.002, 0.005)]
        rows += [('tree', 'aci', N, g, 0.99, 1.0) for g in (0.002, 0.005)]
    out = coverage.choose(summary_rows(rows))
    assert out['N'] == 672  # the tree meets 0.98 at both N, the hybrid at neither: highest hybrid coverage wins
    assert out['gamma'] == 0.005
    assert out['hybrid_at_choice']['rolling']['coverage'] == 0.97


def test_choose_takes_lowest_loss_among_settings_meeting_098():
    rows = [('hybrid', 'fixed7', None, None, 0.95, 10.0)]
    for N, cov, loss in ((672, 0.985, 9.0), (1344, 0.99, 7.0), (2688, 0.97, 1.0)):
        rows += [('hybrid', 'rolling', N, None, cov, loss), ('hybrid', 'mondrian', N, None, 0.9, 5.0)]
        rows += [('hybrid', 'aci', N, g, c, l) for g, c, l in ((0.002, 0.981, 6.0), (0.005, 0.99, 6.5),
                                                                  (0.01, 0.97, 2.0))]
    out = coverage.choose(summary_rows(rows))
    assert out['N'] == 1344  # 2688 has the lowest loss but misses 0.98
    assert out['gamma'] == 0.002  # lowest loss among gamma with coverage >= 0.98
    assert out['rolling_met_098'] and out['aci_met_098']


def test_uncalibrated_forecast_plus_fixed7_reproduces_part1_evaluate():
    start = pd.Timestamp('2024-07-01', tz='UTC')
    idx = pd.date_range(start - pd.Timedelta(days=365), periods=379 * 96, freq='15min')
    rng = np.random.default_rng(0)
    s = pd.Series(10 + np.sin(np.arange(len(idx)) / 10) + rng.normal(0, 0.3, len(idx)), index=idx)
    cases, offsets, reasons = eligible(s, '2024-07-01')
    assert not reasons
    _, ref = evaluate({90: cases[90]}, offsets, 1, '2024-07-01')
    for model in ('hybrid', 'tree'):
        pv, pt, yv, yt, te = uncalibrated(cases[90], offsets, model)
        want = ref[ref.model == model].forecast.to_numpy()
        np.testing.assert_array_equal(fixed7(pt, yv - pv), want)


def test_development_never_reads_confirmation_feeders(tmp_path, monkeypatch):
    assert SITES == tuple(range(1, 41))
    opened = []
    real = zipfile.ZipFile

    def spy(path, *a, **kw):
        opened.append(str(path))
        return real(path, *a, **kw)

    monkeypatch.setattr(coverage.zipfile, 'ZipFile', spy)
    for site in (41, 80, 120):
        with pytest.raises(ValueError, match='development'):
            load(site, tmp_path)
    with pytest.raises(ValueError, match='development'):
        coverage.develop(sites=(1, 41), root=tmp_path, out=tmp_path / 'out')
    assert opened == []
    data = tmp_path / 'hybrid'
    (data / 'feederbw_041-120').mkdir(parents=True)
    t = pd.date_range('2024-01-01', periods=30, freq='min', tz='UTC')
    buf = io.BytesIO()
    pd.DataFrame(dict(feeder=1, timestamp_UTC=t, active_power_kW=1.0)).to_parquet(buf)
    with real(data / 'bw40.zip', 'w') as z:
        z.writestr('feeder_measurement_data_001-040/feeder_001.parquet', buf.getvalue())
    df = load(1, tmp_path)
    assert df.feeder.eq(1).all()
    assert opened == [str(data / 'bw40.zip')]


# ---- Amendment §12: timing, metrics, inference, decision, freeze ----

def gappy(seed=7):
    """Origins with skipped steps (gaps of 1, 5 and 30 quarter-hours) and a short calibration set."""
    k = np.r_[np.arange(100, 130), np.arange(131, 150), np.arange(155, 170), np.arange(200, 230)]
    rng = np.random.default_rng(seed)
    return np.zeros(len(k)), rng.normal(0, 1, len(k)), k, rng.normal(0, 1, 30)


def every_method(p, k, r_cal):
    one = np.zeros(len(k), int), np.zeros(len(r_cal), int)
    return {'fixed7': lambda v: fixed7(p, r_cal),
            'rolling': lambda v: rolling(p, v, k, r_cal, N=10),
            'aci': lambda v: aci(p, v, k, r_cal, N=10, gamma=0.05),
            'mondrian': lambda v: mondrian(p, v, k, r_cal, N=10, block=one[0], block_cal=one[1])[0]}


def test_targets_not_yet_known_at_an_origin_never_move_its_bound():
    p, y, k, r_cal = gappy()
    rng = np.random.default_rng(8)
    moved = 0
    for name, method in every_method(p, k, r_cal).items():
        base = method(y)
        for j in range(len(k)):
            unknown = k >= k[j] - H  # residual of origin k_i is usable from k_i + H + 1 (§12.5)
            changed = y.copy()
            changed[unknown] += rng.uniform(50, 100, unknown.sum())
            other = method(changed)
            done = k <= k[j]
            np.testing.assert_array_equal(base[done], other[done], err_msg=f'{name} at origin {k[j]}')
            moved += int((base != other).any())
    assert moved > 0  # the edits do reach later bounds, so the check is not vacuous


def test_aci_processes_several_errors_that_arrive_at_once_in_order():
    k = np.r_[np.arange(10), 40]  # at origin 40 the residuals of origins 5-9 all become known together
    y = np.array([0, 5, 0, 6, 0, 7, 8, 0, 9, 0, 0], float)  # each spike tops the earlier ones
    p, r_cal = np.zeros(11), np.random.default_rng(9).normal(0, 1, 50)
    gamma = 0.1
    bound, alpha = coverage.aci_path(p, y, k, r_cal, N=1000, gamma=gamma)
    np.testing.assert_array_equal(bound, aci(p, y, k, r_cal, N=1000, gamma=gamma))
    err = (y > bound).astype(float)
    assert err[5:10].sum() >= 2  # several misses among the late arrivals
    np.testing.assert_allclose(alpha[10], alpha[9] + gamma * ((1 - Q) - err[5:10]).sum())
    np.testing.assert_allclose(alpha[9], (1 - Q) + gamma * ((1 - Q) - err[:5]).sum())


def test_scores_report_adjustment_bound_change_miss_size_streak_and_saturation():
    y = np.array([1.0, 5.0, 6.0, 0.0, 7.0, 0.0])
    p = np.zeros(6)
    k = np.array([0, 1, 2, 3, 10, 11])
    bound = np.full(6, 2.0)
    ref = np.full(6, 1.5)
    alpha = np.array([0.02, 0.0, -0.1, 0.5, 1.0, 0.3])
    s = scores(y, bound, p, ref=ref, k=k, alpha=alpha)
    scale = np.abs(y).mean()
    np.testing.assert_allclose([s['mean_adjustment_kw'], s['mean_adjustment_scaled']], [2.0, 200 / scale])
    np.testing.assert_allclose([s['bound_change_kw'], s['bound_change_scaled']], [0.5, 50 / scale])
    np.testing.assert_allclose(s['miss_kw'], np.mean([3.0, 4.0, 5.0]))
    assert s['miss_streak'] == 2  # origins 1, 2 miss in a row; 10 follows a gap so it starts a new run
    np.testing.assert_allclose(s['saturated'], 3 / 6)  # alpha <= 0 or >= 1
    assert 'width_kw' not in s
    clean = scores(np.zeros(3), np.ones(3), np.zeros(3))
    assert np.isnan(clean['miss_kw']) and clean['miss_streak'] == 0 and np.isnan(clean['saturated'])


def test_pick_breaks_ties_by_loss_then_n_then_gamma():
    rows = pd.DataFrame(dict(N=[2688, 1344, 672], gamma=[0.0] * 3, coverage=[0.97, 0.97, 0.97],
                             scaled_loss=[5.0, 4.0, 4.0]))
    assert pick(rows).N == 672  # equal coverage, equal loss: smaller N
    rows = pd.DataFrame(dict(N=[1344] * 3, gamma=[0.01, 0.005, 0.002], coverage=[0.99, 0.985, 0.985],
                             scaled_loss=[3.0, 3.0, 3.0]))
    assert pick(rows).gamma == 0.002  # all meet 0.98, equal loss: smaller gamma


def test_cluster_bootstrap_keeps_a_substations_feeders_together():
    # feeders 0 and 1 share substation 'A' and cancel out; every other feeder is alone and 0
    values = np.array([[1.0], [-1.0], [0.0], [0.0], [0.0], [0.0]])
    draws = coverage.cluster_bootstrap(values, ['A', 'A', 'B', 'C', 'D', 'E'])
    assert draws.shape == (5000, 1)
    np.testing.assert_allclose(draws, 0.0, atol=1e-12)
    alone = coverage.cluster_bootstrap(values, np.arange(6))
    assert np.abs(alone).max() > 0.1
    again = coverage.cluster_bootstrap(values, np.arange(6))
    np.testing.assert_array_equal(alone, again)  # seed 42


def table(cov, loss, loss_f7):
    n = len(cov)
    return pd.DataFrame(dict(coverage=cov, loss=loss, loss_fixed7=loss_f7), index=pd.Index(range(41, 41 + n),
                                                                                          name='site'))


def test_decide_passes_when_all_three_conditions_hold():
    t = table([0.985] * 10, [1.0] * 10, [1.0] * 10)
    out = coverage.decide(t, pd.Series(range(10), index=t.index))
    assert out['a'] and out['b'] and out['c'] and out['verdict'] == 'supported'
    np.testing.assert_allclose([out['coverage'], out['margin'], out['margin_high']], [0.985, -0.05, -0.05])
    assert {'feeder_resampling', 'excluding_shared'} <= set(out['sensitivity'])


def test_decide_fails_on_a_mean_coverage_below_098():
    t = table([0.979] * 10, [1.0] * 10, [1.0] * 10)
    out = coverage.decide(t, pd.Series(range(10), index=t.index))
    assert not out['a'] and out['b'] and out['c'] and out['verdict'] == 'not supported'


def test_decide_fails_on_b_lower_interval_end_below_0975():
    t = table([1.0, 0.962] * 5, [1.0] * 10, [1.0] * 10)
    out = coverage.decide(t, pd.Series(range(10), index=t.index))
    assert out['coverage'] >= 0.98 and out['coverage_low'] < 0.975
    assert out['a'] and not out['b'] and out['c'] and out['verdict'] == 'not supported'


def test_decide_fails_on_c_loss_above_105_percent_of_fixed7():
    t = table([0.985] * 10, [1.1] * 10, [1.0] * 10)
    out = coverage.decide(t, pd.Series(range(10), index=t.index))
    assert out['a'] and out['b'] and not out['c'] and out['verdict'] == 'not supported'


def test_decide_resamples_substations_and_reports_both_sensitivities():
    # substation 0 holds two feeders whose coverages average to 0.98; every other feeder sits at 0.98
    t = table([1.0, 0.96] + [0.98] * 8, [1.0] * 10, [1.0] * 10)
    sub = pd.Series([0, 0] + list(range(1, 9)), index=t.index)
    out = coverage.decide(t, sub, shared=[41, 42])
    np.testing.assert_allclose([out['coverage_low'], out['coverage_high']], [0.98, 0.98])
    feeder = out['sensitivity']['feeder_resampling']
    assert feeder['coverage_low'] < 0.98 - 1e-9 < feeder['coverage_high'] - 2e-9
    excl = out['sensitivity']['excluding_shared']
    assert excl['feeders'] == 8 and out['feeders'] == 10 and out['substations'] == 9


FROZEN_FAKE = {'development_choice.json': {'N': 1344, 'gamma': 0.002, 'rule': 'r'},
               'downloads.json': {'files': [{'name': 'x.zip', 'md5': '0' * 32}]}}


def fake_repo(tmp_path):
    root = tmp_path / 'repo'
    for rel in coverage.FROZEN:
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((coverage.ROOT / rel).read_bytes())
    for name, body in FROZEN_FAKE.items():
        (tmp_path / name).write_text(__import__('json').dumps(body))
    return root


def test_freeze_writes_protocol_and_refuses_to_overwrite(tmp_path):
    root = fake_repo(tmp_path)
    proto = coverage.freeze(out=tmp_path / 'out', code_root=root, choice=tmp_path / 'development_choice.json',
                            downloads=tmp_path / 'downloads.json')
    saved = __import__('json').loads((tmp_path / 'out' / 'protocol.json').read_text())
    assert saved == proto
    assert set(saved['code_sha256']) == set(coverage.FROZEN)
    assert saved['settings']['N'] == 1344 and saved['settings']['gamma'] == 0.002
    assert saved['feeders'] == list(range(41, 121)) and saved['data_md5'] == {'x.zip': '0' * 32}
    for key in ('decision_rule', 'windows', 'package_versions', 'timing'):
        assert saved[key]
    coverage.verify(tmp_path / 'out' / 'protocol.json', root)
    with pytest.raises(coverage.ProtocolError, match='exists'):
        coverage.freeze(out=tmp_path / 'out', code_root=root, choice=tmp_path / 'development_choice.json',
                        downloads=tmp_path / 'downloads.json')


def spy_zip(monkeypatch):
    opened = []
    real = zipfile.ZipFile

    def spy(path, *a, **kw):
        opened.append(str(path))
        return real(path, *a, **kw)

    monkeypatch.setattr(coverage.zipfile, 'ZipFile', spy)
    return opened


def test_confirm_refuses_without_protocol(tmp_path, monkeypatch):
    opened = spy_zip(monkeypatch)
    with pytest.raises(coverage.ProtocolError, match='protocol.json'):
        coverage.confirm(root=tmp_path, out=tmp_path / 'out', code_root=coverage.ROOT)
    assert opened == []


def test_confirm_refuses_when_any_hashed_file_changed(tmp_path, monkeypatch):
    opened = spy_zip(monkeypatch)
    root = fake_repo(tmp_path)
    out = tmp_path / 'out'
    coverage.freeze(out=out, code_root=root, choice=tmp_path / 'development_choice.json',
                    downloads=tmp_path / 'downloads.json')
    for rel in coverage.FROZEN:
        f = root / rel
        original = f.read_bytes()
        f.write_bytes(original + b'\n# edited\n')
        with pytest.raises(coverage.ProtocolError, match='changed'):
            coverage.confirm(root=tmp_path, out=out, code_root=root)
        f.write_bytes(original)
    assert opened == []


def test_confirmation_loader_reads_the_feeder_from_its_own_archive(tmp_path):
    data = tmp_path / 'hybrid' / 'feederbw_041-120'
    data.mkdir(parents=True)
    t = pd.date_range('2024-01-01', periods=5, freq='min', tz='UTC')
    for name, site in (('feeder_measurement_data_041-080.zip', 41), ('feeder_measurement_data_081-120.zip', 81)):
        buf = io.BytesIO()
        pd.DataFrame(dict(feeder=site, timestamp_UTC=t, active_power_kW=float(site))).to_parquet(buf)
        with zipfile.ZipFile(data / name, 'w') as z:
            z.writestr(f'some_folder/feeder_{site:03}.parquet', buf.getvalue())
    assert coverage.load_confirmation(81, tmp_path).active_power_kW.eq(81.0).all()
    assert coverage.load_confirmation(41, tmp_path).feeder.eq(41).all()
    with pytest.raises(ValueError, match='confirmation'):
        coverage.load_confirmation(40, tmp_path)


def test_a_feeder_that_cannot_be_read_stops_the_run_instead_of_being_excluded():
    def loader(site):
        raise ValueError(f'Feeder {site}: 0 matching files')
    with pytest.raises(ValueError, match='0 matching files'):
        coverage.collect([41], loader)


def test_a_feeder_failing_the_data_checks_is_still_excluded_with_its_reason():
    bad = pd.DataFrame(dict(feeder=99, timestamp_UTC=pd.date_range('2024-01-01', periods=3, freq='min', tz='UTC'),
                            active_power_kW=1.0))
    df, excluded = coverage.collect([41], lambda site: bad)
    assert df.empty and len(excluded) == len(coverage.DATES)
    assert all('mismatch' in e['reason'] for e in excluded)


def test_decide_pairs_the_two_losses_within_each_draw():
    # losses move together over a wide range: aci is always 1.04 x fixed7, so the paired margin is always < 0;
    # an unpaired interval of L_aci - 1.05 L_fixed7 would straddle 0
    f7 = np.linspace(0.5, 5.0, 20)
    t = table([0.985] * 20, list(1.04 * f7), list(f7))
    out = coverage.decide(t, pd.Series(range(20), index=t.index))
    assert out['margin_high'] < 0 and out['c']
    d = coverage.cluster_bootstrap(t[['loss', 'loss_fixed7']].to_numpy(), np.arange(20))
    unpaired = d[:, 0] - coverage.MARGIN * np.random.default_rng(1).permutation(d[:, 1])
    assert np.quantile(unpaired, 0.975) > 0


def zips_with(tmp_path, sites):
    data = tmp_path / 'hybrid' / 'feederbw_041-120'
    data.mkdir(parents=True, exist_ok=True)
    for name, block in (('feeder_measurement_data_041-080.zip', range(41, 81)),
                        ('feeder_measurement_data_081-120.zip', range(81, 121))):
        with zipfile.ZipFile(data / name, 'w') as z:
            for s in block:
                if s in sites:
                    z.writestr(f'folder/feeder_{s:03}.parquet', b'x')


def test_preflight_passes_when_every_confirmation_feeder_has_exactly_one_file(tmp_path):
    zips_with(tmp_path, set(coverage.CONFIRM_SITES))
    coverage.preflight(tmp_path)


def test_preflight_refuses_a_missing_feeder_file_before_any_data_is_read(tmp_path):
    zips_with(tmp_path, set(coverage.CONFIRM_SITES) - {97})
    with pytest.raises(coverage.ProtocolError, match='097'):
        coverage.preflight(tmp_path)


def test_committed_detects_an_uncommitted_or_edited_protocol(tmp_path):
    import os, subprocess
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    git = lambda *a: subprocess.run(['git', '-C', str(tmp_path), *a], env=env, check=True, capture_output=True)
    git('init', '-q')
    f = tmp_path / 'protocol.json'
    f.write_text('{"N": 1344}')
    assert not coverage.committed(f)
    git('add', 'protocol.json')
    git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'p')
    assert coverage.committed(f)
    f.write_text('{"N": 672}')
    assert not coverage.committed(f)
