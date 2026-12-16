"""Causal 15-minute household monitoring. Each row represents one UTC day."""
import numpy as np
from sklearn.ensemble import IsolationForest

DAY = 96
KINDS = ("gap", "stuck", "zero", "spike", "step", "drift", "solar", "clock_shift")



def history(days):
    """Same UTC slot over the preceding 28 days. Require at least 14 observations."""
    import warnings
    x = np.asarray(days, float)
    padded = np.pad(x, ((28,0),(0,0)), constant_values=np.nan)
    w = np.lib.stride_tricks.sliding_window_view(padded,28,axis=0)[:-1]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="All-NaN slice encountered")
        med = np.nanmedian(w, axis=2)
        mad = np.nanmedian(np.abs(w-med[...,None]), axis=2)
    med[np.isfinite(w).sum(2)<14] = np.nan
    return med, np.maximum(.10, 1.4826*mad)


def features(x, med, scale, before):
    """Forecast residual uses the last four completed readings. No interpolation."""
    z = (x-med)/scale
    w = np.lib.stride_tricks.sliding_window_view(np.c_[before,x], 8, axis=1)
    prev = w[:,:,:7]
    d = x-prev[:,:,-1]
    residual = x-np.median(prev[:,:,-4:], axis=2)
    amp = np.maximum(.15,scale)
    return np.stack([z, np.abs(z), d/amp, residual/amp,
                     np.ptp(w,axis=2)/amp, x],axis=-1)


def rules(x, before, unknown_pv):
    w = np.lib.stride_tricks.sliding_window_view(np.c_[before,x], 8, axis=1)
    slot = np.arange(DAY)[None,:]
    return {"missing": ~np.isfinite(x),
            "zero_run": (w[:,:,-4:]==0).all(2),
            "flat": (np.ptp(w,axis=2)<1e-6) & (np.abs(x)>.01),
            "daytime_export": (x<-.10) & (slot>=32) & (slot<64) & unknown_pv[:,None]}


def train_forest(sample, seed):
    if not len(sample):
        raise ValueError("No complete training features")
    return IsolationForest(n_estimators=80,max_samples=256,random_state=seed,n_jobs=2).fit(sample)


def sustained(x, med, previous):
    """Minimum excess over two hours. Discard isolated changes, including in the baseline."""
    diff = np.c_[previous,x-med]
    w = np.lib.stride_tricks.sliding_window_view(diff,8,axis=1)
    return np.maximum(0,w.min(2))


def scores(f, forest):
    ok = np.isfinite(f).all(axis=2)
    iso = np.full(ok.shape,np.nan)
    if ok.any():
        iso[ok] = -forest.score_samples(f[ok])
    return {"seasonal": np.abs(f[:,:,0]), "residual": np.abs(f[:,:,3]), "forest":iso}


def calibrate(values,budget):
    """Rank daily maxima on validation only. Use strict exceedance to bound reviews."""
    if not 0<budget<1:
        raise ValueError("Invalid budget")
    ranks = {}
    for k,x in values.items():
        valid = np.isfinite(x).all(1)
        if not valid.any():
            raise ValueError("No fully scoreable validation days")
        ranks[k] = np.sort(x[valid].max(1))
    ranked = combine(values,ranks)
    limits = {}
    for k,x in ranked.items():
        complete = x[np.isfinite(x).all(1)]
        if not len(complete):
            raise ValueError("Empty joint validation")
        limits[k] = float(np.quantile(complete.max(1),1-budget,method="higher"))
    return ranks,limits


def combine(values,ranks):
    parts = [np.where(np.isfinite(x),np.searchsorted(ranks[k],x,side="left")/len(ranks[k]),np.nan)
             for k,x in values.items()]
    return dict(values,combined=np.maximum.reduce(parts))


def detect(f, flags, forest, calibration, persistence):
    ranks,limits,original = calibration
    base = scores(f,forest)
    values = combine(dict(base,sustained=persistence),ranks)
    alarms = {k:v>limits[k] for k,v in values.items()}
    alarms["rules"] = np.logical_or.reduce(list(flags.values()))
    alarms["monitor_v1"] = alarms["rules"] | (combine(base,original[0])["combined"]>original[1]["combined"])
    alarms["monitor"] = alarms["rules"] | alarms["combined"]
    return alarms


def inject(x, kinds, seed):
    """Independent day replays. Every corruption leaves history and other days unchanged."""
    rng = np.random.default_rng(seed)
    y = x.copy()
    spans = []
    for i,k in enumerate(kinds):
        n = int(rng.choice([8,16,24,32]))
        a = int(rng.integers(8,DAY-n+1))
        strength = float(rng.choice([.5,1.5,3.]))
        if k=="solar":
            a,n=32,32
        if k=="spike":
            n=1
        b=a+n
        v=y[i,a:b]
        if k=="gap":
            v[:]=np.nan
        elif k=="stuck":
            v[:]=x[i,a-1]
        elif k=="zero":
            v[:]=0
        elif k=="spike" or k=="step":
            v+=strength
        elif k=="drift":
            v+=np.linspace(strength/n,strength,n)
        elif k=="solar":
            v-=strength*np.sin(np.pi*(np.arange(n)+.5)/n)
        elif k=="clock_shift":
            v[:]=x[i,a-4:b-4]
        else:
            raise ValueError(k)
        spans.append((a,b))
    return y,np.asarray(spans)


def evaluate(clean, altered, spans, selected):
    """One event and one matched negative window per pair, one decision per window."""
    a,b = spans.T
    t = np.arange(DAY)
    mask = (t>=a[:,None]) & (t<b[:,None]) & selected[:,None]
    hit = (altered & mask).any(1)
    control = (clean & mask).any(1)
    tp,fp,n = int(hit.sum()),int(control.sum()),int(selected.sum())
    delays = (np.argmax(altered & mask,axis=1)[hit]-a[hit]+1)*15
    return dict(n=n,tp=tp,fp=fp,fn=n-tp,new_hits=int((hit & ~control).sum()),
                precision=tp/(tp+fp) if tp+fp else None,recall=tp/n if n else None,
                f1=2*tp/(n+tp+fp) if n else None,
                delay_min=float(np.median(delays)) if tp else None)
