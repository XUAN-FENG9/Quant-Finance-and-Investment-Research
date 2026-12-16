"""Planted-signal laboratory (manuscript Exhibits 15 and 16).

Each project tests NF families of NV variants. With probability PI the
project contains one real signal family (family 0), whose variants load
a_j = 0.8 * U(0.85, 1.00) on a factor with true annual Sharpe ratio M_ANN;
all other families have no true value. Within each family, variants share a
family component, so that null families have pairwise correlation RHO_W.
Optionally (RHO_X > 0) every trial also loads on one component common to
all families, so that variants of different families have correlation
RHO_X. The researcher keeps the variant with the best in-sample Sharpe
ratio over T months, then applies one of four adoption rules:

  A  single-test t-statistic of the best variant above 2.0
  B  deflated Sharpe ratio above 0.95, but counting only the 3 final
     specifications disclosed (dispersion taken among the winning family's
     variants), as in a write-up prepared after the fact
  C  deflated Sharpe ratio above 0.95 on the full ledger (clusters joined at
     correlation 0.5; dispersion across cluster Sharpe ratios)
  D  deflated Sharpe ratio above 0.90 on the full ledger and a positive
     Sharpe ratio in one sealed holdout run of H months

A fifth rule, reported only in the supplement, checks how Rule C depends on
the way trials are counted:

  C_all  as C, but every trial in the ledger is counted (N = NF * NV) and the
         dispersion is that of all trials' Sharpe ratios

Live performance is measured over LIVE further months.

An adopted signal counts as real only if the selected variant itself belongs
to the real family (true Sharpe ratio above zero). A variant from a family
with no value that wins in a project that also contains a real family is a
false adoption. (The output also reports false_share_project_level, which
counts an adoption as false only when its project contains no real signal.)

Because each project adopts at most one signal, V/R is 0 or 1 whenever R > 0.
The share of adopted signals that are false, pooled over projects, therefore
estimates the positive false discovery rate pFDR = E[V/R | R > 0]
(Storey 2002), and false adoptions divided by projects estimates the false
discovery rate FDR = E[V / max(R, 1)] of Benjamini and Hochberg (1995) for a
single project. Neither is an error rate that any of the rules controls.

Common random numbers. Every scenario uses the same random numbers as the
base case. The first 264 months of every series (180 development, 48
holdout, 36 live) and the first 20 variants of every family are drawn from
the main stream in a fixed order, so the base case is the same in every
run. Months or variants that a
scenario needs beyond these (a 20-year development sample, an 8-year
holdout, 40 variants per family, the common cross-family component) come
from a second stream that is drawn in full in every scenario. A shorter
sample uses the first T development months and the first H holdout months.
Differences between scenarios therefore reflect the parameter change, not
new random draws.
"""
import json, time
import numpy as np
from scipy.stats import norm, skew, kurtosis
from common import sharpe_m, expected_max_z, cluster_trials, cluster_sharpes, ANNUALIZE

BASE = dict(P=3000, PI=0.25, M_ANN=0.60, RHO_W=0.78, RHO_X=0.0, T=180, H=48, LIVE=36, NF=6, NV=20, seed=7)

T0, H0, L0, NV0 = 180, 48, 36, 20      # dimensions drawn from the main stream (fixed order)
XT, XH, XNV = 60, 48, 20               # extra months and variants available from the second stream
NX = XT + XH                           # extra months appended to a main-stream series
NFULL = T0 + XT + H0 + XH + L0         # length of a series drawn wholly from the second stream


def _dsr(x, N, V):
    s = sharpe_m(x); g3 = skew(x); g4 = kurtosis(x, fisher=False)
    sr0 = np.sqrt(V) * expected_max_z(N)
    return norm.cdf((s - sr0) * np.sqrt(len(x) - 1) / np.sqrt(max(1 - g3 * s + (g4 - 1) / 4 * s ** 2, 1e-6)))


def _draw(rng, rng2, NF):
    """All random numbers for one project, in a fixed order (main stream)."""
    u = rng.random()
    zf = rng.standard_normal(T0 + H0 + L0)
    G = np.empty((NF, T0 + H0 + L0)); U = np.empty((NF, NV0)); E = np.empty((NF, NV0, T0 + H0 + L0))
    for k in range(NF):
        G[k] = rng.standard_normal(T0 + H0 + L0)
        for v in range(NV0):
            U[k, v] = rng.uniform(0.85, 1.0)
            E[k, v] = rng.standard_normal(T0 + H0 + L0)
    # second stream: always drawn in full, so that it is the same in every scenario
    x = dict(zf=rng2.standard_normal(NX), G=rng2.standard_normal((NF, NX)),
             E=rng2.standard_normal((NF, NV0, NX)), U=rng2.uniform(0.85, 1.0, size=(NF, XNV)),
             Enew=rng2.standard_normal((NF, XNV, NFULL)), h=rng2.standard_normal(NFULL))
    return u, zf, G, U, E, x


def _main(base, extra, T, H):
    """Development, holdout and live months of a main-stream series (extra months from stream 2)."""
    dev = base[..., :min(T, T0)]
    if T > T0:
        dev = np.concatenate([dev, extra[..., :T - T0]], axis=-1)
    hold = base[..., T0:T0 + min(H, H0)]
    if H > H0:
        hold = np.concatenate([hold, extra[..., XT:XT + H - H0]], axis=-1)
    return np.concatenate([dev, hold, base[..., T0 + H0:]], axis=-1)


def _full(vec, T, H):
    """Development, holdout and live months of a series drawn wholly from stream 2."""
    return np.concatenate([vec[..., :T], vec[..., T0 + XT:T0 + XT + H], vec[..., T0 + XT + H0 + XH:]], axis=-1)


def run(P, PI, M_ANN, RHO_W, RHO_X, T, H, LIVE, NF, NV, seed):
    assert T <= T0 + XT and H <= H0 + XH and LIVE == L0 and NV <= NV0 + XNV
    rng = np.random.default_rng(seed)
    rng2 = np.random.default_rng(np.random.SeedSequence([seed, 1]))
    m = M_ANN / np.sqrt(12)
    rules = ['A', 'B', 'C', 'D', 'C_all']
    adopt = {r: np.zeros(P, bool) for r in rules}
    live = np.zeros(P); truth = np.zeros(P, bool); true_sr_sel = np.zeros(P); kcount = np.zeros(P, int); vdisp = np.zeros(P)
    sel_real = np.zeros(P, bool)   # the selected variant itself belongs to the real family
    d2 = RHO_X
    for p in range(P):
        u, zf, G, U, E, x = _draw(rng, rng2, NF)
        real = u < PI
        truth[p] = real
        f = m + _main(zf, x['zf'], T, H)
        h = _full(x['h'], T, H)
        X = []; fam = []; load = []
        for k in range(NF):
            a = 0.8 if (real and k == 0) else 0.0
            b = np.sqrt(max(RHO_W - a ** 2 - d2, 0.0))
            g = _main(G[k], x['G'][k], T, H)
            for v in range(NV):
                if v < NV0:
                    aj = a * U[k, v]; e = _main(E[k, v], x['E'][k, v], T, H)
                else:
                    aj = a * x['U'][k, v - NV0]; e = _full(x['Enew'][k, v - NV0], T, H)
                c = np.sqrt(1 - aj ** 2 - b ** 2 - d2)
                r = aj * f + b * g + c * e
                if d2 > 0:
                    r = r + np.sqrt(d2) * h
                X.append(r); fam.append(k); load.append(aj)
        X = np.array(X).T; dev = X[:T]
        s = sharpe_m(dev); j = int(s.argmax()); best = dev[:, j]
        lab = cluster_trials(dev, 0.5)
        K = len(set(lab)); kcount[p] = K
        csr = cluster_sharpes(dev, lab)
        V = csr.var(ddof=1) if K > 1 else s.var(ddof=1)
        vdisp[p] = np.sqrt(V)
        famj = np.array(fam) == fam[j]
        Vh = sharpe_m(dev[:, famj]).var(ddof=1)
        hold = sharpe_m(X[T:T + H, j])
        dC = _dsr(best, K, V)
        adopt['A'][p] = s[j] * np.sqrt(T) > 2.0
        adopt['B'][p] = _dsr(best, 3, Vh) > 0.95
        adopt['C'][p] = dC > 0.95
        adopt['D'][p] = (dC > 0.90) and (hold > 0)
        adopt['C_all'][p] = _dsr(best, NF * NV, s.var(ddof=1)) > 0.95
        live[p] = sharpe_m(X[T + H:, j]) * ANNUALIZE
        true_sr_sel[p] = load[j] * M_ANN
        sel_real[p] = load[j] > 0
    res = {}
    S = int(truth.sum())
    for r in rules:
        a = adopt[r]; na = int(a.sum())
        # an adopted signal is real only if the selected variant has a positive true Sharpe ratio
        nf = int((a & ~sel_real).sum()); nt = int((a & sel_real).sum())
        nf_proj = int((a & ~truth).sum())
        pf = nf / na if na else float('nan')
        dr = nt / S if S else float('nan')
        res[r] = dict(adopted=na, false=nf, true=nt,
                      false_share=pf, false_share_se=float(np.sqrt(pf * (1 - pf) / na)) if na else float('nan'),
                      discovery_rate=dr, discovery_rate_se=float(np.sqrt(dr * (1 - dr) / S)) if S else float('nan'),
                      fdr_per_project=nf / P, false_per_100=100 * nf / P, true_per_100=100 * nt / P,
                      live_sr=float(live[a].mean()) if na else float('nan'),
                      live_sr_true=float(live[a & sel_real].mean()) if nt else float('nan'),
                      live_sr_false=float(live[a & ~sel_real].mean()) if nf else float('nan'),
                      true_sr_adopted=float(true_sr_sel[a].mean()) if na else float('nan'),
                      false_share_project_level=nf_proj / na if na else float('nan'),
                      adopt_rate=na / P)
    res['meta'] = dict(P=P, PI=PI, M_ANN=M_ANN, RHO_W=RHO_W, RHO_X=RHO_X, T=T, H=H, LIVE=LIVE, NF=NF, NV=NV,
                       seed=seed, real=S, real_selected=int(sel_real.sum()), mean_clusters=float(kcount.mean()),
                       mean_cluster_sr_dispersion_m=float(vdisp.mean()), null_sr_sd_m=float(1 / np.sqrt(T - 1)),
                       true_sr_real_family_mean=float(0.8 * 0.925 * M_ANN))
    return res


SCENARIOS = [
    ('Base case', {}),
    ('Share of projects with a real signal: 10%', dict(PI=0.10)),
    ('Share of projects with a real signal: 50%', dict(PI=0.50)),
    ('Signal strength: true SR about 0.30', dict(M_ANN=0.40)),
    ('Signal strength: true SR about 0.59', dict(M_ANN=0.80)),
    ('Correlation within families: 0.50', dict(RHO_W=0.50)),
    ('Correlation within families: 0.90', dict(RHO_W=0.90)),
    ('Correlation across families: 0.30', dict(RHO_X=0.30)),
    ('Variants per family: 10 (60 trials)', dict(NV=10)),
    ('Variants per family: 40 (240 trials)', dict(NV=40)),
    ('Development sample: 10 years', dict(T=120)),
    ('Development sample: 20 years', dict(T=240)),
    ('Holdout: 2 years', dict(H=24)),
    ('Holdout: 8 years', dict(H=96)),
]


if __name__ == '__main__':
    import sys
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    out = {}
    for name, ch in SCENARIOS:
        if which == 'base' and name != 'Base case':
            continue
        t0 = time.time()
        par = dict(BASE); par.update(ch)
        out[name] = run(**par)
        print(name, f'{time.time() - t0:.1f}s',
              {r: (out[name][r]['adopted'], round(out[name][r]['false_share'], 3),
                   round(out[name][r]['discovery_rate'], 3)) for r in ['A', 'B', 'C', 'D', 'C_all']}, flush=True)
    json.dump(out, open('outputs/lab.json' if which == 'all' else 'outputs/lab_base.json', 'w'), indent=1)
