"""The simulated research project in the manuscript (seed 73): the numbers in
the step-by-step example and in Exhibits 6, 8, 9 and 10.

Data-generating process (all returns monthly, each trial scaled to unit
volatility):

  r_j,t = a_j * f_t + b_k * g_k,t + c_j * e_j,t
  f_t   = m + N(0,1),   m = 0.60 / sqrt(12)   (common tone factor, true annual SR 0.60)
  g_k,t = N(0,1)        (family component shared by the 30 variants of family k)
  e_j,t = N(0,1)        (idiosyncratic component)

Family loadings a_k = 0.80, 0.75, 0.55, 0.50, 0.30, 0.20, 0.10, 0.05; each
variant draws a_j = a_k * U(0.85, 1.00); b_k = sqrt(0.78 - a_k^2) and
c_j = sqrt(1 - a_j^2 - b_k^2), so every trial has unit variance and true
monthly Sharpe ratio a_j * m (annual 0.60 * a_j).

LLM-scored family (20 variants): the same structure with a_k = 0.80 plus an
identity-linked component l_t = 0.32 + 0.35 * N(0,1) in every month of the
development sample and the holdout (both precede the assumed training
cutoff of the model). The anonymized version omits l_t. In the simulation
this component stands for memory of later outcomes and anonymization removes
exactly that component; both are simplifications (see the manuscript).

Timing error: the affected run of the selected variant adds a same-day
component 0.12 + 0.30 * N(0,1).

Development sample: 180 months; sealed holdout: 48 months.
All random draws come from one seed in a fixed order, so every reported
number reproduces exactly.
"""
import json
import numpy as np
from scipy.stats import norm
from common import (sharpe_m, expected_max_z, psr, deflated_sharpe, cluster_trials,
                    cluster_sharpes, neff_nyholt, neff_li_ji, silhouette_clusters,
                    bootstrap_null_max, neff_from_expected_max, ANNUALIZE)

SEED = 73
T, H = 180, 48
M_ANN = 0.60
FAMILY_LOADINGS = [0.80, 0.75, 0.55, 0.50, 0.30, 0.20, 0.10, 0.05]
FAMILY_NAMES = ['F1 Q&A net tone, orthogonal to SUE', 'F2 Full-call net tone, orthogonal to SUE',
                'F3 Change in tone vs. prior call', 'F4 Negative-word share', 'F5 Uncertainty words',
                'F6 Litigious and constraining words', 'F7 Presentation-section tone',
                'F8 Analysts’ question tone']
HOLDS = [5, 10, 21, 42, 63]
WEIGHTS = ['equal weight', 'value weight', 'signal weight']
UNIVERSE = ['ex-micro-caps', 'all stocks']
LEDGER_ENTRIES = 272          # 240 valid + 20 LLM-scored + 12 voided timing runs
COST_ANN, VOL_ANN = 0.013, 0.10


def spec(i):
    """Specification of dictionary trial i (0..239): family, holding period, weighting, universe."""
    v = i % 30
    return dict(family=i // 30 + 1, hold_days=HOLDS[v // 6], weighting=WEIGHTS[(v % 6) // 2],
                universe=UNIVERSE[v % 2])


def simulate(seed=SEED):
    rng = np.random.default_rng(seed)
    m = M_ANN / np.sqrt(12)
    f = m + rng.standard_normal(T + H)
    R, fam, load = [], [], []
    for k, a in enumerate(FAMILY_LOADINGS):
        g = rng.standard_normal(T + H)
        b = np.sqrt(0.78 - a ** 2)
        for v in range(30):
            aj = a * rng.uniform(0.85, 1.0)
            c = np.sqrt(max(1 - aj ** 2 - b ** 2, 0.05))
            e = rng.standard_normal(T + H)
            R.append(aj * f + b * g + c * e); fam.append(k); load.append(aj)
    R = np.array(R).T
    leak = 0.32 + 0.35 * rng.standard_normal(T + H)
    g = rng.standard_normal(T + H)
    b = np.sqrt(0.78 - 0.64)
    L, La, load_llm = [], [], []
    for v in range(20):
        aj = 0.80 * rng.uniform(0.85, 1.0)
        c = np.sqrt(1 - aj ** 2 - b ** 2)
        e = rng.standard_normal(T + H)
        base = aj * f + b * g + c * e
        L.append(base + leak); La.append(base); load_llm.append(aj)
    L, La = np.array(L).T, np.array(La).T
    # selection among the valid dictionary trials, then the timing-error draw
    sr_dev = sharpe_m(R[:T]) * ANNUALIZE
    j = int(sr_dev.argmax())
    bug = R[:T, j] + 0.12 + 0.30 * rng.standard_normal(T)
    return dict(R=R, fam=np.array(fam), load=np.array(load), L=L, La=La,
                load_llm=np.array(load_llm), leak=leak, j=j, bug=bug, m=m)


def analyze(sim, B=10000, boot_seed=2026):
    R, fam, j = sim['R'], sim['fam'], sim['j']
    dev = R[:T]
    best = dev[:, j]
    sr_trials_m = sharpe_m(dev)
    sr_trials = sr_trials_m * ANNUALIZE
    out = dict(T=T, H=H, selected_index=j, selected_spec=spec(j))
    # ------------------------------------------------------------- headline values
    d1 = deflated_sharpe(best, 1, 0.0)             # no deflation (single test)
    out.update(sr_best_m=d1['sr_m'], sr_best_ann=d1['sr_ann'], skew=d1['skew'], kurt=d1['kurt'],
               t_stat=d1['sr_m'] * np.sqrt(T), psr_zero=d1['dsr'])
    out['true_sr_selected_ann'] = float(sim['load'][j] * M_ANN)
    f1 = fam == 0
    out['true_sr_F1_range_ann'] = [float(sim['load'][f1].min() * M_ANN), float(sim['load'][f1].max() * M_ANN)]
    out['true_sr_by_family_mean_ann'] = [float(sim['load'][fam == k].mean() * M_ANN) for k in range(8)]
    out['holdout_sr_ann'] = float(sharpe_m(R[T:, j]) * ANNUALIZE)
    out['holdout_t'] = out['holdout_sr_ann'] * np.sqrt(H / 12)
    out['net_sr_dev'] = out['sr_best_ann'] - COST_ANN / VOL_ANN
    out['net_sr_holdout'] = out['holdout_sr_ann'] - COST_ANN / VOL_ANN
    out['bug_sr_ann'] = float(sharpe_m(sim['bug']) * ANNUALIZE)
    # ------------------------------------------------------------- LLM family
    L, La = sim['L'], sim['La']
    llm = sharpe_m(L[:T]) * ANNUALIZE
    llm_anon = sharpe_m(La[:T]) * ANNUALIZE
    jl = int(llm.argmax())
    out.update(llm_best_ann=float(llm.max()), llm_best_anon_ann=float(llm_anon[jl]),
               llm_anon_best_ann=float(llm_anon.max()),
               llm_median_ann=float(np.median(llm)), llm_anon_median_ann=float(np.median(llm_anon)),
               llm_best_holdout_ann=float(sharpe_m(L[T:, jl]) * ANNUALIZE),
               llm_true_sr_mean_ann=float(sim['load_llm'].mean() * M_ANN))
    out['F1_median_ann'] = float(np.median(sr_trials[f1]))
    # ------------------------------------------------------------- correlations
    C = np.corrcoef(dev, rowvar=False)
    iu = np.triu_indices(30, 1)
    out['within_family_corr'] = [float(C[np.ix_(fam == k, fam == k)][iu].mean()) for k in range(8)]
    cross = np.array([[C[np.ix_(fam == a, fam == b)].mean() for b in range(8)] for a in range(8)])
    out['cross_family_corr'] = cross.tolist()
    # ------------------------------------------------------------- family summaries
    out['family_median_ann'] = [float(np.median(sr_trials[fam == k])) for k in range(8)]
    out['family_max_ann'] = [float(sr_trials[fam == k].max()) for k in range(8)]
    out['share_trials_above_05'] = float((sr_trials > 0.5).mean())
    # ------------------------------------------------------------- dispersion inputs (monthly)
    sig_trials = float(sr_trials_m.std(ddof=1))
    sig_null = float(1 / np.sqrt(T - 1))
    lab05 = cluster_trials(dev, 0.5)
    csr05 = cluster_sharpes(dev, lab05)
    sig_clusters = float(csr05.std(ddof=1))
    out.update(sigma_trials_m=sig_trials, sigma_null_m=sig_null, sigma_clusters_m=sig_clusters,
               K_base=int(len(set(lab05))), cluster_sizes_base=[int((lab05 == c).sum()) for c in sorted(set(lab05))],
               cluster_sr_base_ann=(csr05 * ANNUALIZE).tolist())
    # the rule in the plan (nine trials, dispersion across clusters) and all 272 ledger entries
    plan_dsr = deflated_sharpe(best, out['K_base'] + 1, sig_clusters)
    all_dsr = deflated_sharpe(best, LEDGER_ENTRIES, sig_trials)
    out['plan_rule'] = dict(n_eff=out['K_base'] + 1, sr0_ann=plan_dsr['sr0_ann'], dsr=plan_dsr['dsr'])
    out['all_entries'] = dict(n_eff=LEDGER_ENTRIES, sr0_ann=all_dsr['sr0_ann'], dsr=all_dsr['dsr'])
    # ------------------------------------------------------------- alternative estimates of N_eff
    rows = []
    def add(method, n_eff, note, sig_c=None):
        r = dict(method=method, n_eff=float(n_eff), note=note)
        for name, sg in [('trials', sig_trials), ('null', sig_null)]:
            d = deflated_sharpe(best, n_eff, sg)
            r['sr0_ann_' + name] = d['sr0_ann']; r['dsr_' + name] = d['dsr']
        if sig_c is not None:
            d = deflated_sharpe(best, n_eff, sig_c)
            r['sigma_clusters_m'] = sig_c
            r['sr0_ann_clusters'] = d['sr0_ann']; r['dsr_clusters'] = d['dsr']
        rows.append(r)
    add('No correction (selected variant only)', 1, 'ignores the search')
    add('Signal families in the plan, plus LLM family', 9, '8 + 1')
    for rho in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]:
        lab = cluster_trials(dev, rho)
        K = len(set(lab))
        sc = float(cluster_sharpes(dev, lab).std(ddof=1)) if K > 1 else None
        add(f'Clustering, join at correlation {rho:.1f}, plus LLM family', K + 1, f'K = {K}', sc)
    kbest, sbest, sil = silhouette_clusters(dev)
    labk = None
    add('Clustering, cut chosen by silhouette score, plus LLM family', kbest + 1, f'K = {kbest}, silhouette {sbest:.3f}')
    out['silhouette_scores'] = sil
    add('Eigenvalues: Nyholt (2004), plus LLM family', neff_nyholt(C) + 1, 'M_eff on 240 valid trials')
    add('Eigenvalues: Li and Ji (2005), plus LLM family', neff_li_ji(C) + 1, 'M_eff on 240 valid trials')
    # max-matching: the number of independent trials with the same expected maximum
    rng = np.random.default_rng(boot_seed)
    maxima240, sd240 = bootstrap_null_max(dev, B, rng)
    n_match = neff_from_expected_max(maxima240.mean(), sd240)
    add('Max-matching by resampling (inverts Equation 3), plus LLM family', n_match + 1,
        f'E[max] = {maxima240.mean() * ANNUALIZE:.3f} annualized')
    add('All valid trials', 240, 'counts near-copies as new ideas')
    add('All simulated trials (valid + LLM)', 260, '')
    add('All ledger entries', LEDGER_ENTRIES, 'includes 12 voided reruns')
    out['neff_table'] = rows
    # ------------------------------------------------------------- reality check (no N needed)
    devall = np.hstack([dev, L[:T]])
    rng2 = np.random.default_rng(boot_seed + 1)
    maxima260, sd260 = bootstrap_null_max(devall, B, rng2)
    obs = out['sr_best_m']
    out['reality_check'] = dict(
        B=B, trials=devall.shape[1],
        p_value=float((maxima260 >= obs).mean()),
        null_max_mean_ann=float(maxima260.mean() * ANNUALIZE),
        null_max_q95_ann=float(np.quantile(maxima260, 0.95) * ANNUALIZE),
        null_max_q99_ann=float(np.quantile(maxima260, 0.99) * ANNUALIZE),
        sd_single_trial_m=sd260,
        p_value_240=float((maxima240 >= obs).mean()),
        null_max_mean_240_ann=float(maxima240.mean() * ANNUALIZE),
        null_max_q95_240_ann=float(np.quantile(maxima240, 0.95) * ANNUALIZE),
        n_match_240=float(n_match), sd_single_trial_240_m=sd240)
    # ------------------------------------------------------------- DSR as a function of N_eff
    grid = np.unique(np.round(np.logspace(0, np.log10(400), 300)).astype(int))
    curves = {'N': grid.tolist()}
    for name, sg in [('clusters', sig_clusters), ('trials', sig_trials), ('null', sig_null)]:
        curves[name] = [float(deflated_sharpe(best, n, sg)['dsr']) for n in grid]
        # break-even N where DSR = 0.95 (real-valued)
        s, g3, g4 = out['sr_best_m'], out['skew'], out['kurt']
        def gap(n):
            return psr(s, sg * expected_max_z(n), T, g3, g4)[0] - 0.95
        from scipy.optimize import brentq
        try:
            out['breakeven_N_' + name] = float(brentq(gap, 1.000001, 1e7))
        except ValueError:
            out['breakeven_N_' + name] = None
    out['dsr_curves'] = curves
    # ------------------------------------------------------------- trial-level table
    trials = []
    for i in range(240):
        sp = spec(i)
        trials.append(dict(index=i, family=sp['family'], family_name=FAMILY_NAMES[sp['family'] - 1],
                           hold_days=sp['hold_days'], weighting=sp['weighting'], universe=sp['universe'],
                           true_sr_ann=float(sim['load'][i] * M_ANN), sr_dev_ann=float(sr_trials[i]),
                           sr_holdout_ann=float(sharpe_m(R[T:, i]) * ANNUALIZE), cluster_rho05=int(lab05[i]),
                           status='Valid' + ('; best variant' if i == j else '')))
    for v in range(20):
        trials.append(dict(index=240 + v, family=9, family_name='F9 LLM-scored tone',
                           hold_days=None, weighting=None, universe=None,
                           true_sr_ann=float(sim['load_llm'][v] * M_ANN), sr_dev_ann=float(llm[v]),
                           sr_dev_anonymized_ann=float(llm_anon[v]),
                           sr_holdout_ann=float(sharpe_m(L[T:, v]) * ANNUALIZE), cluster_rho05=None,
                           status='Voided: fails anonymization check'))
    out['trials'] = trials
    return out


if __name__ == '__main__':
    sim = simulate()
    res = analyze(sim)
    json.dump(res, open('outputs/case.json', 'w'), indent=1, default=float)
    keys = ['selected_index', 'sr_best_ann', 't_stat', 'psr_zero', 'true_sr_selected_ann', 'holdout_sr_ann',
            'holdout_t', 'net_sr_dev', 'net_sr_holdout', 'bug_sr_ann', 'llm_best_ann', 'llm_anon_best_ann',
            'llm_median_ann', 'llm_anon_median_ann', 'llm_best_holdout_ann', 'F1_median_ann', 'K_base',
            'sigma_trials_m', 'sigma_null_m', 'sigma_clusters_m', 'breakeven_N_clusters',
            'breakeven_N_trials', 'breakeven_N_null']
    for k in keys:
        print(k, res[k])
    print('rule in the plan', res['plan_rule']); print('all ledger entries', res['all_entries'])
    for r in res['neff_table']:
        print(r)
    print(res['reality_check'])
