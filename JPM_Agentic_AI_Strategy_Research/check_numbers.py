"""Check every simulation-based number quoted in the manuscript against the outputs.

Usage:  python check_numbers.py path/to/manuscript.docx   (the Word file; a .md or .txt copy also works)

Each check recomputes a value from outputs/*.json, formats it as the manuscript
does, and confirms that the formatted text appears in the manuscript next to
its context words. The script prints one line per check and exits with an error
if any check fails. It also writes outputs/number_checks.csv.
"""
import csv, json, math, re, sys
import numpy as np

def docx_text(path):
    """Text of a Word file: one line per paragraph, one '| a | b |' line per table row."""
    import zipfile, xml.etree.ElementTree as ET
    W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
    body = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml')).find(W + 'body')

    def ptext(el):
        out = []
        for node in el.iter():
            if node.tag in (W + 't', M + 't') and node.text:
                out.append(node.text)
            elif node.tag in (W + 'tab', W + 'br'):
                out.append(' ')
        return ''.join(out)
    lines = []
    for child in body:
        if child.tag == W + 'p':
            lines.append(ptext(child))
        elif child.tag == W + 'tbl':
            for tr in child.iter(W + 'tr'):
                lines.append('| ' + ' | '.join(ptext(tc).strip() for tc in tr.findall(W + 'tc')) + ' |')
            lines.append('')
    return '\n'.join(lines)


md_path = sys.argv[1] if len(sys.argv) > 1 else '../manuscript.docx'
text = docx_text(md_path) if md_path.lower().endswith('.docx') else open(md_path, encoding='utf-8').read()
flat = re.sub(r'\s+', ' ', text)
c = json.load(open('outputs/case.json'))
m = json.load(open('outputs/max_sharpe.json'))
lab = json.load(open('outputs/lab.json'))
base = lab['Base case']
rows = {r['method']: r for r in c['neff_table']}
trials = [t for t in c['trials'] if t['family'] <= 8]
checks = []


def chk(name, value, fmt, context, where=None):
    """value: number; fmt: format string; context: words that must appear within 400 characters."""
    s = fmt.format(value)
    ok = False
    for mt in re.finditer(re.escape(s), flat):
        window = flat[max(0, mt.start() - 400): mt.end() + 400]
        if all(w in window for w in context):
            ok = True
            break
    checks.append(dict(check=name, value=value, quoted=s, context=' | '.join(context), found=ok))


def cond(name, ok, detail):
    checks.append(dict(check=name, value=detail, quoted='', context='condition', found=bool(ok)))


# ---------------------------------------------------------------- the simulated project
chk('Best LLM-scored backtest', c['llm_best_ann'], '{:.2f}', ['LLM-scored family'])
chk('Best dictionary backtest with the timing error', c['bug_sr_ann'], '{:.2f}', ['dictionary'])
chk('Best valid dictionary variant', c['sr_best_ann'], '{:.2f}', ['1.24 to'])
chk('LLM family median, original text', c['llm_median_ann'], '{:.2f}', ['median'])
chk('LLM family median, anonymized', c['llm_anon_median_ann'], '{:.2f}', ['1.52 to'])
chk('Net development Sharpe ratio', c['net_sr_dev'], '{:.2f}', ['0.86 to', 'costs'])
chk('Test-set Sharpe ratio, gross', c['holdout_sr_ann'], '{:.2f}', ['test set'])
chk('Test-set Sharpe ratio, net', c['net_sr_holdout'], '{:.2f}', ['after costs'])
chk('Test-set t-statistic', c['holdout_t'], '{:.1f}', ['t-statistic of about'])
chk('True Sharpe ratio of the selected variant', c['true_sr_selected_ann'], '{:.2f}', ['true Sharpe ratio of the selected variant'])
chk('True Sharpe ratio range in F1, low', c['true_sr_F1_range_ann'][0], '{:.2f}', ['range from'])
chk('True Sharpe ratio range in F1, high', c['true_sr_F1_range_ann'][1], '{:.2f}', ['range from'])
cond('Best backtest "nearly doubles" the truth (ratio 1.8 to 2.0)', 1.8 <= c['sr_best_ann'] / c['true_sr_selected_ann'] < 2.0,
     round(c['sr_best_ann'] / c['true_sr_selected_ann'], 3))
cond('LLM family "about four times" its true Sharpe ratio (3.5 to 4.5)',
     3.5 <= c['llm_best_ann'] / c['llm_true_sr_mean_ann'] <= 4.5, round(c['llm_best_ann'] / c['llm_true_sr_mean_ann'], 3))
chk('LLM true Sharpe ratio', c['llm_true_sr_mean_ann'], '{:.2f}', ['four times'])
chk('Anonymized Sharpe ratio of the best LLM variant (research log)', c['llm_best_anon_ann'], '{:.2f}', ['anonymized SR'])
chk('Best LLM variant on the test set', c['llm_best_holdout_ann'], '{:.2f}', ['test set'])
chk('Median of the strongest dictionary family', c['F1_median_ann'], '{:.2f}', ['strongest dictionary family'])
chk('t-statistic of the best variant', c['t_stat'], '{:.1f}', ['t-statistic of'])
chk('Clusters at correlation 0.5', c['K_base'], '{:d}', ['clusters'])
cond('Timing error inflates by more than 40%', c['bug_sr_ann'] / c['sr_best_ann'] - 1 > 0.40, round(c['bug_sr_ann'] / c['sr_best_ann'] - 1, 3))
share_0_05 = float(np.mean([(0 <= t['sr_dev_ann'] <= 0.5) for t in trials]))
cond('"Most" valid trials lie between 0 and 0.5', share_0_05 > 0.5, round(share_0_05, 3))
# research log extract
def trial_sr(fam, hold, weight, univ):
    for t in trials:
        if t['family'] == fam and t['hold_days'] == hold and t['weighting'] == weight and t['universe'] == univ:
            return t['sr_dev_ann']
chk('Research log T-0019 (F2, 42 days, signal weight, ex-micro-caps)', trial_sr(2, 42, 'signal weight', 'ex-micro-caps'), '{:.2f}', ['T-0019'])
chk('Research log T-0088 (F5, 5 days, signal weight, all stocks)', trial_sr(5, 5, 'signal weight', 'all stocks'), '{:.2f}', ['T-0088'])
chk('Research log T-0204 (F8, 10 days, value weight, all stocks)', trial_sr(8, 10, 'value weight', 'all stocks'), '{:.2f}', ['T-0204'])
sel = c['selected_spec']
cond('Selected variant is F1, 63 days, equal weight, ex-micro-caps',
     (sel['family'], sel['hold_days'], sel['weighting'], sel['universe']) == (1, 63, 'equal weight', 'ex-micro-caps'), str(sel))
# ---------------------------------------------------------------- Exhibit 7
i10, i200, i1000 = m['N'].index(10), m['N'].index(200), m['N'].index(1000)
chk('Exhibit 7: best of 10', m['ind_mean'][i10], '{:.2f}', ['10 independent trials'])
chk('Exhibit 7: best of 200', m['ind_mean'][i200], '{:.2f}', ['200 trials'])
chk('Exhibit 7: best of 1,000', m['ind_mean'][i1000], '{:.2f}', ['1,000 trials'])
gap = max(abs(a - b) for a, b in zip(m['ind_mean'][1:], m['theory'][1:]))
cond('Equation 3 within 0.015 of the simulation (N >= 2)', gap < 0.015, round(gap, 4))
cond('Test-set averages within 0.03 of zero', max(abs(v) for v in m['oos_mean']) < 0.03, round(max(abs(v) for v in m['oos_mean']), 4))
cond('Test-set standard errors about 0.01', 0.007 <= min(m['oos_se']) and max(m['oos_se']) <= 0.014, (round(min(m['oos_se']), 4), round(max(m['oos_se']), 4)))
cond('Searches: 4,000 for N <= 200 and 1,500 above', all(r == (4000 if n <= 200 else 1500) for n, r in zip(m['N'], m['reps'])), str(m['reps']))
# ---------------------------------------------------------------- Exhibits 8 and 9
chk('Monthly Sharpe ratio of the best variant', c['sr_best_m'], '{:.3f}', ['monthly Sharpe ratio of'])
chk('Skewness', c['skew'], '{:.2f}', ['skewness'])
chk('Kurtosis', c['kurt'], '{:.2f}', ['kurtosis'])
chk('Dispersion across trials (monthly)', c['sigma_trials_m'], '{:.3f}', ['dispersion'])
chk('Single-trial dispersion (monthly)', c['sigma_null_m'], '{:.3f}', ['179'])
chk('Dispersion across clusters (monthly)', c['sigma_clusters_m'], '{:.3f}', ['cluster'])
chk('Rule in the plan: hurdle', c['plan_rule']['sr0_ann'], '{:.2f}', ['hurdle'])
chk('Rule in the plan: DSR', c['plan_rule']['dsr'], '{:.2f}', ['deflated Sharpe ratio'])
chk('All 272 entries: hurdle', c['all_entries']['sr0_ann'], '{:.2f}', ['272'])
chk('All 272 entries: DSR', c['all_entries']['dsr'], '{:.2f}', ['272'])
wf = c['within_family_corr']
chk('Within-family correlation, lowest', min(wf), '{:.2f}', ['correlations between'])
chk('Within-family correlation, highest', max(wf), '{:.2f}', ['correlations between'])
for rho, n in [(0.3, 6), (0.6, 10), (0.7, 27), (0.8, 187)]:
    r = rows[f'Clustering, join at correlation {rho:.1f}, plus LLM family']
    chk(f'Clusters + 1 at correlation {rho}', r['n_eff'], '{:.0f}', ['gives'])
chk('Li and Ji effective trials', rows['Eigenvalues: Li and Ji (2005), plus LLM family']['n_eff'], '{:.0f}', ['Li and Ji'])
chk('Nyholt effective trials', rows['Eigenvalues: Nyholt (2004), plus LLM family']['n_eff'], '{:.0f}', ['Nyholt'])
sil = rows['Clustering, cut chosen by silhouette score, plus LLM family']
cond('Silhouette cut gives the same 8 clusters', sil['n_eff'] == 9, sil['note'])
chk('Null expected maximum by resampling (240 trials)', c['reality_check']['null_max_mean_240_ann'], '{:.2f}', ['luck alone'])
mm = rows['Max-matching by resampling (inverts Equation 3), plus LLM family']
chk('Resampling count', mm['n_eff'], '{:.0f}', ['about'])
chk('DSR at the resampling count (single-trial dispersion)', mm['dsr_null'], '{:.2f}', ['resampling'])
chk('Reality check p-value, 260 trials', c['reality_check']['p_value'], '{:.3f}', ['p-value'])
chk('Reality check share of searches, 260 trials', 100 * c['reality_check']['p_value'], '{:.1f}%', ['resampled searches'])
chk('Reality check p-value, 240 trials', c['reality_check']['p_value_240'], '{:.3f}', ['240 valid trials'])
chk('Break-even count, cross-sectional dispersion', c['breakeven_N_trials'], '{:.0f}', ['about'])
chk('Break-even count, single-trial dispersion', c['breakeven_N_null'], '{:.0f}', ['12'])
# Exhibit 9 table rows
labels = {'No correction (selected variant only)': 'No correction',
          'Clustering, join at correlation 0.5, plus LLM family': 'join at correlation 0.5',
          'Max-matching by resampling (inverts Equation 3), plus LLM family': 'Resampling (same expected',
          'All ledger entries': 'All entries in the research log', 'All valid trials': 'All valid trials'}
for key, lab_ in labels.items():
    r = rows[key]
    line = next((l for l in text.split('\n') if l.startswith('|') and lab_ in l), '')
    cells = [x.strip() for x in line.strip('|').split('|')]
    want = [f"{r['n_eff']:.0f}", f"{r['sr0_ann_trials']:.2f}", f"{r['dsr_trials']:.2f}", f"{r['sr0_ann_null']:.2f}", f"{r['dsr_null']:.2f}"]
    cond(f'Exhibit 9 row: {lab_}', cells[1:6] == want, ' '.join(want))
# ---------------------------------------------------------------- laboratory (Exhibits 14 and 15)
A, B, C, D = (base[k] for k in 'ABCD')
chk('Projects with a real signal', base['meta']['real'], '{:d}', ['contain a real signal'])
chk('Rule A real signals found (%)', 100 * A['discovery_rate'], '{:.0f}%', ['real signals'])
chk('Rule A false adoptions per 100', A['false_per_100'], '{:.0f}', ['per 100 projects'])
chk('Rule A true adoptions per 100', A['true_per_100'], '{:.0f}', ['real ones'])
chk('Rule A share false (%)', 100 * A['false_share'], '{:.0f}%', ['no value'])
chk('Rule A live SR', A['live_sr'], '{:.2f}', ['live Sharpe ratio'])
chk('Rule C cut in false adoptions (%)', round(100 * (1 - C['false_per_100'] / A['false_per_100']), -1), '{:.0f}%', ['cuts false adoptions'])
chk('Rule C false adoptions per 100', C['false_per_100'], '{:.0f}', ['per 100 projects'])
chk('Rule C live SR', C['live_sr'], '{:.2f}', ['live Sharpe ratio'])
cond('Rule C finds about one real signal in five', 0.18 <= C['discovery_rate'] <= 0.22, round(C['discovery_rate'], 3))
chk('Rule D finds more real signals than C (%)', round(100 * (D['discovery_rate'] / C['discovery_rate'] - 1), -1), '{:.0f}%', ['more real signals'])
chk('Rule D live SR', D['live_sr'], '{:.2f}', ['live Sharpe ratio'])
for r_, se in zip('ABCD', [A, B, C, D]):
    chk(f'Standard error of Rule {r_} false share', se['false_share_se'], '{:.3f}', ['standard errors'])
chk('Rule B false adoptions per 100', B['false_per_100'], '{:.0f}', ['per 100 projects'])
chk('Rule D false adoptions per 100', D['false_per_100'], '{:.0f}', ['per 100 projects'])
cond('Rule D finds half as many real signals as Rule B', 0.45 <= D['discovery_rate'] / B['discovery_rate'] <= 0.55, round(D['discovery_rate'] / B['discovery_rate'], 3))
scen = list(lab.values())
ratio = max(max(v['C']['false_per_100'], v['D']['false_per_100']) / min(v['A']['false_per_100'], v['B']['false_per_100']) for v in scen)
cond('Rules C and D at least 60% fewer false adoptions per project', ratio <= 0.40, round(ratio, 3))
cond('Rule D finds more real signals than Rule C in every scenario', all(v['D']['discovery_rate'] > v['C']['discovery_rate'] for v in scen), '')
mn = min(v[r_]['false_share'] for v in scen for r_ in 'ABCD')
cond('Share of adoptions false never below 23%', mn >= 0.225, round(mn, 3))
p10, p50 = lab['Share of projects with a real signal: 10%'], lab['Share of projects with a real signal: 50%']
cond('PI = 10%: about two-thirds false under C and D', all(0.6 <= p10[r_]['false_share'] <= 0.7 for r_ in 'CD'), (round(p10['C']['false_share'], 3), round(p10['D']['false_share'], 3)))
cond('PI = 50%: about one in four false under C and D', all(0.2 <= p50[r_]['false_share'] <= 0.27 for r_ in 'CD'), (round(p50['C']['false_share'], 3), round(p50['D']['false_share'], 3)))
w = lab['Signal strength: true SR about 0.30']['C']
cond('Weak signals: Rule C finds fewer than one in ten, most adoptions false', w['discovery_rate'] < 0.1 and w['false_share'] > 0.5, (round(w['discovery_rate'], 3), round(w['false_share'], 3)))
nv = [lab['Variants per family: 10 (60 trials)']['C']['false_per_100'], C['false_per_100'], lab['Variants per family: 40 (240 trials)']['C']['false_per_100']]
for v_ in nv:
    chk('Rule C false adoptions per 100 by family size', v_, '{:.1f}', ['variants'])
chk('Rule C false adoptions per 100, correlation across families 0.30', lab['Correlation across families: 0.30']['C']['false_per_100'], '{:.1f}', ['across families'])
chk('Rule C false adoptions per 100, correlation within families 0.90', lab['Correlation within families: 0.90']['C']['false_per_100'], '{:.1f}', ['near copies'])
chk('Clusters counted at correlation 0.50 within families', lab['Correlation within families: 0.50']['meta']['mean_clusters'], '{:.0f}', ['about'])
mx_ab = max(max(v[r_]['false_share_se'], v[r_]['discovery_rate_se']) for v in scen for r_ in 'AB')
mx_cd = max(max(v[r_]['false_share_se'], v[r_]['discovery_rate_se']) for v in scen for r_ in 'CD')
cond('Exhibit 15 standard errors at most 0.03 (A, B) and 0.04 (C, D)', mx_ab <= 0.03 and mx_cd <= 0.045, (round(mx_ab, 4), round(mx_cd, 4)))
# Exhibit 15 table: every cell
names = {'Base case': 'Base case', 'Share of projects with a real signal: 10%': 'Real signal in 10% of projects',
         'Share of projects with a real signal: 50%': 'Real signal in 50% of projects',
         'Signal strength: true SR about 0.30': 'True Sharpe ratio about 0.30', 'Signal strength: true SR about 0.59': 'True Sharpe ratio about 0.59',
         'Correlation within families: 0.50': 'Correlation within families 0.50', 'Correlation within families: 0.90': 'Correlation within families 0.90',
         'Correlation across families: 0.30': 'Correlation across families 0.30', 'Variants per family: 10 (60 trials)': '10 variants per family',
         'Variants per family: 40 (240 trials)': '40 variants per family', 'Development sample: 10 years': 'Development sample 10 years',
         'Development sample: 20 years': 'Development sample 20 years', 'Holdout: 2 years': 'Test set 2 years', 'Holdout: 8 years': 'Test set 8 years'}
for k, nm in names.items():
    v = lab[k]
    want = [f"{v[r_]['false_share']:.2f}" for r_ in 'ABCD'] + [f"{v[r_]['discovery_rate']:.2f}" for r_ in 'ABCD']
    line = next((l for l in text.split('\n') if l.startswith('| ' + nm + ' |')), '')
    cells = [x.strip() for x in line.strip('|').split('|')][1:]
    cond(f'Exhibit 15 row: {nm}', cells == want, ' '.join(want))

ok = all(ch['found'] for ch in checks)
with open('outputs/number_checks.csv', 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=['check', 'value', 'quoted', 'context', 'found'])
    wr.writeheader(); wr.writerows(checks)
for ch in checks:
    print(('PASS ' if ch['found'] else 'FAIL ') + ch['check'] + (f"  [{ch['quoted']}]" if ch['quoted'] else f"  ({ch['value']})"))
print(f"\n{sum(ch['found'] for ch in checks)} of {len(checks)} checks passed")
sys.exit(0 if ok else 1)
