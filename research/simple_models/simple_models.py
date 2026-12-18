"""Backtest simple, explainable share forecasts against last year's shares (naive).
Same protocol as src/share_baseline.py: held-out FY2018-FY2025, each predicted from earlier years only,
EPS=1e-4 floor, log score per release; winner rule AS-20 (release- and equal-weighted mean log score
both better, >=6/8 year wins, gap <0.0005 is a tie that goes to naive)."""
import sys, numpy as np, pandas as pd
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
EPS = 1e-4
df = pd.read_csv(sys.argv[1])
W = df.pivot(index="fiscal_year", columns="state", values="releases").fillna(0).astype(float)
S = W.div(W.sum(1), axis=0)
states = list(W.columns)
ADJ = """AL:FL,GA,MS,TN AZ:CA,CO,NM,NV,UT AR:LA,MO,MS,OK,TN,TX CA:AZ,NV,OR CO:AZ,KS,NE,NM,OK,UT,WY
CT:MA,NY,RI DE:MD,NJ,PA DC:MD,VA FL:AL,GA GA:AL,FL,NC,SC,TN ID:MT,NV,OR,UT,WA,WY IL:IA,IN,KY,MO,WI
IN:IL,KY,MI,OH IA:IL,MN,MO,NE,SD,WI KS:CO,MO,NE,OK KY:IL,IN,MO,OH,TN,VA,WV LA:AR,MS,TX ME:NH
MD:DC,DE,PA,VA,WV MA:CT,NH,NY,RI,VT MI:IN,OH,WI MN:IA,ND,SD,WI MS:AL,AR,LA,TN MO:AR,IA,IL,KS,KY,NE,OK,TN
MT:ID,ND,SD,WY NE:CO,IA,KS,MO,SD,WY NV:AZ,CA,ID,OR,UT NH:MA,ME,VT NJ:DE,NY,PA NM:AZ,CO,OK,TX,UT
NY:CT,MA,NJ,PA,VT NC:GA,SC,TN,VA ND:MN,MT,SD OH:IN,KY,MI,PA,WV OK:AR,CO,KS,MO,NM,TX OR:CA,ID,NV,WA
PA:DE,MD,NJ,NY,OH,WV RI:CT,MA SC:GA,NC SD:IA,MN,MT,ND,NE,WY TN:AL,AR,GA,KY,MO,MS,NC,VA TX:AR,LA,NM,OK
UT:AZ,CO,ID,NM,NV,WY VT:MA,NH,NY VA:DC,KY,MD,NC,TN,WV WA:ID,OR WV:KY,MD,OH,PA,VA WI:IA,IL,MI,MN
WY:CO,ID,MT,NE,SD,UT AK: HI:"""
nb = {}
for tok in ADJ.split():
    k, v = tok.split(":"); nb[k] = [x for x in v.split(",") if x]
idx = {s: i for i, s in enumerate(states)}
A = np.zeros((len(states),) * 2)
for s, ns in nb.items():
    for n in ns: A[idx[s], idx[n]] = 1
deg = A.sum(1); Pw = np.where(deg[:, None] > 0, A / np.maximum(deg, 1)[:, None], 0) + np.diag(deg == 0)  # random walk; isolated stay

def norm(p): p = np.asarray(p, float) + EPS; return p / p.sum()
def logscore(p, y): return float((y * np.log(p)).sum() / y.sum())

def lazy(past, lam):            # lazy Markov chain: keep last year's place w.p. 1-lam, else redraw from long-run pi
    pi = past.mean().to_numpy(); return (1 - lam) * past.iloc[-1].to_numpy() + lam * pi
def diffuse(past, lam):         # one heat-equation step on the state-border graph
    p = past.iloc[-1].to_numpy(); return (1 - lam) * p + lam * p @ Pw
def momentum(past, b):          # carry part of last year's log change forward
    a, c = np.log(past.iloc[-1].to_numpy() + EPS), np.log(past.iloc[-2].to_numpy() + EPS)
    return np.exp(a + b * (a - c))

def tune(fn, grid, past, start=3):  # choose the parameter by one-step log score inside the training years only
    best, bv = None, -np.inf
    for g in grid:
        v = sum(logscore(norm(fn(past.iloc[:k], g)), W.loc[past.index[k]].to_numpy())
                for k in range(start, len(past)))
        if v > bv: best, bv = g, v
    return best

def feats(Sh, t):               # features for predicting year t from years < t (one row per state)
    p1, p2, p3 = (Sh.loc[t - k].to_numpy() for k in (1, 2, 3))
    l1 = np.log(p1 + EPS)
    nbr = (Pw @ p1) / np.maximum(Pw @ p2, EPS)
    return np.c_[l1, l1 - np.log(p2 + EPS), l1 - np.log((p1 + p2 + p3) / 3 + EPS), np.log(nbr + EPS),
                 np.full(len(p1), np.log(W.loc[t - 1].sum() / W.loc[t - 2].sum()))]
def tree_model(past_years, t, model):
    X, y, w = [], [], []
    for u in past_years:
        if u - 3 < S.index.min(): continue
        X.append(feats(S, u)); y.append(np.log(S.loc[u].to_numpy() + EPS) - np.log(S.loc[u - 1].to_numpy() + EPS))
        w.append(W.loc[u].to_numpy())  # weight by releases so tiny states don't dominate
    X, y, w = np.vstack(X), np.concatenate(y), np.concatenate(w)
    model.fit(X, y, sample_weight=w)
    return np.exp(np.log(S.loc[t - 1].to_numpy() + EPS) + model.predict(feats(S, t)))

rows, params = [], []
for fy in range(2018, 2026):
    past = S.loc[S.index < fy]; y = W.loc[fy].to_numpy()
    lam = tune(lazy, np.linspace(0, .5, 51), past); d = tune(diffuse, np.linspace(0, .3, 31), past)
    b = tune(momentum, np.linspace(-.5, .5, 21), past, start=3)
    preds = {"naive": past.iloc[-1].to_numpy(), "mean3": past.iloc[-3:].mean().to_numpy(),
             "lazy_markov": lazy(past, lam), "graph_diffusion": diffuse(past, d), "momentum": momentum(past, b),
             "lazy_markov_fixed_0.08": lazy(past, 0.08)}
    yrs = [u for u in past.index]
    if len([u for u in yrs if u - 3 >= S.index.min()]) >= 1:
        preds["decision_tree_depth2"] = tree_model(yrs, fy, DecisionTreeRegressor(max_depth=2, min_samples_leaf=10))
        preds["random_forest"] = tree_model(yrs, fy, RandomForestRegressor(300, min_samples_leaf=5, random_state=0))
    params.append({"fy": fy, "lazy_lambda": lam, "diffusion_lambda": d, "momentum_beta": b})
    for m, p in preds.items():
        p = norm(p)
        rows.append({"fy": fy, "method": m, "releases": y.sum(), "log_score": logscore(p, y),
                     "mae_pts": 100 * np.mean(np.abs(p - y / y.sum()))})
bt = pd.DataFrame(rows)
print(pd.DataFrame(params).to_string(index=False))
nv = bt[bt.method == "naive"].set_index("fy").log_score
out = []
for m, g in bt.groupby("method"):
    g = g.set_index("fy"); gap = g.log_score - nv
    out.append({"method": m, "years": len(g), "rw_log": np.average(g.log_score, weights=g.releases),
                "ew_log": g.log_score.mean(), "naive_rw": np.average(nv[g.index], weights=g.releases),
                "naive_ew": nv[g.index].mean(), "mae_rw": np.average(g.mae_pts, weights=g.releases),
                "wins": int((gap >= 0.0005).sum()), "gaps": " ".join(f"{x:+.4f}" for x in gap)})
o = pd.DataFrame(out)
o["passes_AS20"] = (o.rw_log > o.naive_rw) & (o.ew_log > o.naive_ew) & (o.wins >= 6)
pd.set_option("display.width", 250)
print(o.sort_values("rw_log", ascending=False).round(4).to_string(index=False))
bt.to_csv(sys.argv[2], index=False)
