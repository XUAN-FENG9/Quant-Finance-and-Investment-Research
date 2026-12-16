"""Build the supplement workbook from outputs/*.json (values) with live Excel formulas
that recompute Equations 3 and 4, the deflated Sharpe ratios of Exhibit 9, and the
laboratory measures of Exhibits 15 and 16.

Usage: python make_workbook.py OUTPUT.xlsx
"""
import csv, json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = sys.argv[1] if len(sys.argv) > 1 else 'Supplement_Workbook.xlsx'
c = json.load(open('outputs/case.json'))
m = json.load(open('outputs/max_sharpe.json'))
lab = json.load(open('outputs/lab.json'))
checks = list(csv.DictReader(open('outputs/number_checks.csv', encoding='utf-8')))

F = 'Arial'
f_body = Font(name=F, size=10)
f_in = Font(name=F, size=10, color='0000FF')          # values copied from the Python outputs
f_link = Font(name=F, size=10, color='008000')        # links to another sheet
f_head = Font(name=F, size=10, bold=True, color='FFFFFF')
f_title = Font(name=F, size=13, bold=True)
f_bold = Font(name=F, size=10, bold=True)
f_note = Font(name=F, size=9, italic=True, color='475569')
fill_head = PatternFill('solid', fgColor='0B1F3A')
fill_key = PatternFill('solid', fgColor='FFF2CC')
thin = Side(style='thin', color='BFBFBF')
wrap = Alignment(wrap_text=True, vertical='top')
wb = Workbook()


def sheet(name, title, note=None):
    ws = wb.create_sheet(name)
    ws['A1'] = title; ws['A1'].font = f_title
    if note:
        ws['A2'] = note; ws['A2'].font = f_note
    return ws


def header(ws, row, cols, widths=None):
    for j, h in enumerate(cols, start=1):
        cell = ws.cell(row=row, column=j, value=h)
        cell.font = f_head; cell.fill = fill_head; cell.alignment = Alignment(wrap_text=True, vertical='center')
    if widths:
        for j, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def put(ws, r, col, v, font=f_body, fmt=None):
    cell = ws.cell(row=r, column=col, value=v)
    cell.font = font
    if fmt:
        cell.number_format = fmt
    return cell


# ============================================================== README
ws = wb.active; ws.title = 'README'
ws['A1'] = 'Online supplement workbook'; ws['A1'].font = f_title
ws['A2'] = ('Agentic AI for Systematic Strategy Research: A Step-by-Step Tutorial from Research Question to Investment '
            'Committee Memo. The Journal of Portfolio Management, special issue on agentic AI.'); ws['A2'].font = f_body
rows = [
    ('Sheet', 'Contents', 'Article'),
    ('Parameters', 'Every simulation parameter and random seed', 'Appendix'),
    ('Ex7_BestBacktest', 'Best in-sample Sharpe ratio versus the number of trials; Equation 3 recomputed with Excel formulas', 'Exhibit 7'),
    ('Case_Trials', 'All 260 simulated trials of the example: specification, true, development, anonymized and holdout Sharpe ratios', 'Exhibits 6, 8, 10'),
    ('Case_Summary', 'Headline numbers of the example recomputed from Case_Trials with formulas', 'Example; Exhibits 5, 6, 10'),
    ('DSR_Calculator', 'Equations 3 and 4 as live formulas; the deflated Sharpe ratio under every count in Exhibit 9', 'Exhibits 8, 9'),
    ('Ex8_DSR_Curves', 'Deflated Sharpe ratio as a function of the effective number of trials, Python and Excel', 'Exhibit 8, Panel B'),
    ('Reality_Check', "White's reality check and the resampled null maximum", 'Exhibit 9 notes'),
    ('LLM_Anonymization', 'The 20 LLM-scored trials before and after anonymization', 'Exhibit 10'),
    ('Ex15_Lab_Base', 'Planted-signal laboratory, base case: counts and the measures recomputed with formulas', 'Exhibit 15'),
    ('Ex16_Lab_Sensitivity', 'All 14 scenarios: counts, measures with formulas, and the table as printed', 'Exhibit 16'),
    ('Number_Check', 'The 111 automated checks of quoted numbers against the code outputs', 'whole article'),
]
for i, (a, b, cc) in enumerate(rows):
    r = 4 + i
    for j, v in enumerate((a, b, cc), start=1):
        cell = ws.cell(row=r, column=j, value=v)
        cell.font = f_head if i == 0 else f_body
        if i == 0:
            cell.fill = fill_head
        cell.alignment = wrap
legend = [
    'Conventions',
    'Blue figures are values copied from the Python outputs (outputs/*.json). Black figures are Excel formulas. Green figures link to another sheet.',
    'Sharpe ratios inside formulas are monthly; reported Sharpe ratios are annualized by multiplying by SQRT(12). T = 180 development months, 48 holdout months.',
    'Kurtosis is ordinary (non-excess) kurtosis, equal to 3 for normal returns. Skewness and kurtosis are the population moments computed by scipy.stats.',
    'Equation 3 uses the Euler-Mascheroni constant 0.5772156649 and is defined for N >= 2; with N = 1 the hurdle is zero.',
    'Columns headed "Diff" show Excel minus Python; columns headed "Check" read OK when the difference is below 1E-9.',
    'All data are simulated. The Python code in the same supplement reproduces every value (run_all.py).',
]
for i, t in enumerate(legend):
    cell = ws.cell(row=18 + i, column=1, value=t)
    cell.font = f_bold if i == 0 else f_body
ws.column_dimensions['A'].width = 24; ws.column_dimensions['B'].width = 100; ws.column_dimensions['C'].width = 26

# ============================================================== Parameters
ws = sheet('Parameters', 'Simulation parameters and seeds')
header(ws, 4, ['Item', 'Value', 'Where used'], [52, 34, 40])
pars = [
    ('Euler-Mascheroni constant (gamma)', 0.5772156649, 'Equation 3'),
    ('Development months, T', 180, 'All exhibits'),
    ('Holdout months, H', 48, 'Exhibits 7, 8, 15, 16'),
    ('Live months (laboratory)', 36, 'Exhibits 15, 16'),
    ('Seed, Exhibit 7', 20261129, 'max_sharpe.py'),
    ('Searches per N (N <= 200; N > 200)', '4,000; 1,500', 'Exhibit 7'),
    ('Correlation of correlated trials, Exhibit 7', 0.6, 'Exhibit 7'),
    ('Seed, simulated project', 73, 'case_world.py'),
    ('Bootstrap seeds (240 trials; 260 trials)', '2026; 2027', 'Exhibit 9'),
    ('Bootstrap draws', 10000, 'Exhibit 9'),
    ('True annual Sharpe ratio of the tone factor', 0.60, 'Example and laboratory'),
    ('Family loadings F1 to F8', '0.80, 0.75, 0.55, 0.50, 0.30, 0.20, 0.10, 0.05', 'Example'),
    ('Variant loading', 'family loading x U(0.85, 1.00)', 'Example and laboratory'),
    ('Family component variance', '0.78 - (family loading)^2', 'Example'),
    ('LLM memory component (monthly, standardized)', 'mean 0.32, sd 0.35', 'Example'),
    ('Timing-error component (monthly, standardized)', 'mean 0.12, sd 0.30', 'Example'),
    ('Trading cost; volatility', '1.3% a year; 10%', 'Example'),
    ('Clustering threshold (rule in the plan)', 'average correlation 0.5', 'Exhibits 8, 9, 15, 16'),
    ('Seed, laboratory', 7, 'lab.py'),
    ('Projects per scenario', 3000, 'Exhibits 15, 16'),
    ('Share of projects with a real signal (base)', 0.25, 'Exhibits 15, 16'),
    ('Families x variants per project (base)', '6 x 20', 'Exhibits 15, 16'),
    ('Correlation within families (base); across families', '0.78; 0', 'Exhibits 15, 16'),
    ('Real family loading', '0.8 x U(0.85, 1.00)', 'Exhibits 15, 16'),
    ('Adoption rules', 'A: t > 2.0. B: DSR > 0.95 counting 3 disclosed specifications. C: DSR > 0.95 counting clusters at 0.5. '
     'D: DSR > 0.90 as in C and holdout SR > 0', 'Exhibits 15, 16'),
    ('Second random stream, laboratory', 'SeedSequence([7, 1]): extra months, variants and the cross-family component', 'lab.py'),
]
for i, (a, b, cc) in enumerate(pars):
    put(ws, 5 + i, 1, a); put(ws, 5 + i, 2, b, f_in); put(ws, 5 + i, 3, cc)
GAMMA = "Parameters!$B$5"

# ============================================================== Exhibit 7
ws = sheet('Ex7_BestBacktest', 'Exhibit 7: best in-sample Sharpe ratio versus the number of trials (annualized)',
           'Columns B to J are Python outputs. Column K recomputes Equation 3 with Excel formulas: SQRT(12/T) * bracket of Equation 3, with sigma = 1/SQRT(T).')
header(ws, 4, ['N', 'Searches', 'Mean best, independent', '10th pct', '90th pct', 'Mean best, correlated 0.6', 'Holdout mean',
               'Holdout SE', 'Equation 3 (Python)', 'Exact E[max] (Python)', 'Equation 3 (Excel)', 'Diff', 'Simulation minus Eq. 3'],
       [8, 10, 14, 10, 10, 14, 12, 11, 14, 14, 14, 11, 14])
for i in range(len(m['N'])):
    r = 5 + i
    vals = [m['N'][i], m['reps'][i], m['ind_mean'][i], m['ind_p10'][i], m['ind_p90'][i], m['cor_mean'][i],
            m['oos_mean'][i], m['oos_se'][i], m['theory'][i], m['theory_exact'][i]]
    for j, v in enumerate(vals, start=1):
        put(ws, r, j, v, f_in, '0' if j <= 2 else '0.0000')
    put(ws, r, 11, f'=IF(A{r}<2,0,SQRT(12/Parameters!$B$6)*((1-{GAMMA})*NORMSINV(1-1/A{r})+{GAMMA}*NORMSINV(1-1/(A{r}*EXP(1)))))', fmt='0.0000')
    put(ws, r, 12, f'=K{r}-I{r}', fmt='0.0E+00')
    put(ws, r, 13, f'=C{r}-K{r}', fmt='0.0000')
r = 5 + len(m['N']) + 1
put(ws, r, 1, 'Largest |simulation - Eq. 3| for N >= 2', f_bold)
put(ws, r, 13, f'=MAX(MAX(M6:M{4 + len(m["N"])}),-MIN(M6:M{4 + len(m["N"])}))', fmt='0.0000')
put(ws, r + 1, 1, 'Largest |holdout mean|', f_bold)
put(ws, r + 1, 7, f'=MAX(MAX(G5:G{4 + len(m["N"])}),-MIN(G5:G{4 + len(m["N"])}))', fmt='0.0000')

# ============================================================== Case trials
ws = sheet('Case_Trials', 'The simulated research project: all 260 trials',
           'Rows 5-244: 240 dictionary trials (F1-F8, 30 variants each). Rows 245-264: 20 LLM-scored trials (F9). Sharpe ratios annualized.')
cols = ['Index', 'Family', 'Family name', 'Holding days', 'Weighting', 'Universe', 'True SR', 'Development SR',
        'Development SR, anonymized', 'Holdout SR', 'Cluster at 0.5', 'Status', 'Development SR, monthly']
header(ws, 4, cols, [7, 7, 34, 9, 13, 13, 9, 12, 13, 10, 9, 30, 12])
for i, t in enumerate(c['trials']):
    r = 5 + i
    vals = [t['index'], t['family'], t['family_name'], t['hold_days'], t['weighting'], t['universe'], t['true_sr_ann'],
            t['sr_dev_ann'], t.get('sr_dev_anonymized_ann'), t['sr_holdout_ann'], t['cluster_rho05'], t['status']]
    for j, v in enumerate(vals, start=1):
        put(ws, r, j, v, f_in if j in (7, 8, 9, 10) else f_body, '0.0000' if j in (7, 8, 9, 10) else None)
    put(ws, r, 13, f'=H{r}/SQRT(12)', fmt='0.000000')
D0, D1, L0, L1 = 5, 244, 245, 264

# ============================================================== Case summary
ws = sheet('Case_Summary', 'Headline numbers of the example, recomputed with formulas',
           'Formulas read Case_Trials. Python values are copied from outputs/case.json for comparison.')
header(ws, 4, ['Quantity', 'Excel', 'Python', 'Diff', 'Check', 'Where in the article'], [58, 13, 13, 11, 8, 40])
H = 'Case_Trials!'
best = f'MAX({H}H{D0}:H{D1})'
pos = f'MATCH({best},{H}H{D0}:H{D1},0)'
lbest = f'MAX({H}H{L0}:H{L1})'
lpos = f'MATCH({lbest},{H}H{L0}:H{L1},0)'
items = [
    ('Best valid dictionary Sharpe ratio', f'={best}', c['sr_best_ann'], 'Example; Exhibits 5, 6, 8'),
    ('Index of the selected trial', f'=INDEX({H}A{D0}:A{D1},{pos})', c['selected_index'], 'F1, 63 days, equal weight, ex-micro-caps'),
    ('True Sharpe ratio of the selected variant', f'=INDEX({H}G{D0}:G{D1},{pos})', c['true_sr_selected_ann'], 'What the Committee Receives'),
    ('Lowest true Sharpe ratio in F1', f'=MIN({H}G5:G34)', c['true_sr_F1_range_ann'][0], 'What the Committee Receives'),
    ('Highest true Sharpe ratio in F1', f'=MAX({H}G5:G34)', c['true_sr_F1_range_ann'][1], 'What the Committee Receives'),
    ('Holdout Sharpe ratio of the selected variant', f'=INDEX({H}J{D0}:J{D1},{pos})', c['holdout_sr_ann'], 'Example; Exhibit 5'),
    ('Holdout t-statistic', '=B10*SQRT(48/12)', c['holdout_t'], 'What the Committee Receives'),
    ('Annual trading cost', 0.013, 0.013, 'Input'),
    ('Annual volatility', 0.10, 0.10, 'Input'),
    ('Net development Sharpe ratio', '=B5-B12/B13', c['net_sr_dev'], 'Deflate and cost the result'),
    ('Net holdout Sharpe ratio', '=B10-B12/B13', c['net_sr_holdout'], 'Request the holdout'),
    ('Monthly Sharpe ratio of the selected variant', '=B5/SQRT(12)', c['sr_best_m'], 'Exhibit 8 notes'),
    ('t-statistic of the selected variant (Equation 2)', '=B16*SQRT(Parameters!$B$6)', c['t_stat'], 'Deflating the Sharpe Ratio'),
    ('Best LLM-scored Sharpe ratio', f'={lbest}', c['llm_best_ann'], 'Run the variants'),
    ('Anonymized Sharpe ratio of the best LLM variant', f'=INDEX({H}I{L0}:I{L1},{lpos})', c['llm_best_anon_ann'], 'Exhibit 6'),
    ('Holdout Sharpe ratio of the best LLM variant', f'=INDEX({H}J{L0}:J{L1},{lpos})', c['llm_best_holdout_ann'], 'What the Model Remembers'),
    ('Median LLM Sharpe ratio, original text', f'=MEDIAN({H}H{L0}:H{L1})', c['llm_median_ann'], 'Exhibit 10'),
    ('Median LLM Sharpe ratio, anonymized', f'=MEDIAN({H}I{L0}:I{L1})', c['llm_anon_median_ann'], 'Exhibit 10'),
    ('Mean true Sharpe ratio of the LLM variants', f'=AVERAGE({H}G{L0}:G{L1})', c['llm_true_sr_mean_ann'], 'What the Committee Receives'),
    ('Median Sharpe ratio of F1 (strongest dictionary family)', f'=MEDIAN({H}H5:H34)', c['F1_median_ann'], 'Exhibit 10'),
    ('Share of valid trials with Sharpe ratio above 0.5', f'=COUNTIF({H}H{D0}:H{D1},">0.5")/240', c['share_trials_above_05'], 'Exhibit 8'),
    ('Dispersion of the 240 trials\' monthly Sharpe ratios (A)', f'=STDEV({H}M{D0}:M{D1})', c['sigma_trials_m'], 'Exhibits 8, 9'),
    ('Dispersion of one trial\'s estimate under the null (B)', '=1/SQRT(Parameters!$B$6-1)', c['sigma_null_m'], 'Exhibits 8, 9'),
    ('Sharpe ratio of the run with the timing error', c['bug_sr_ann'], c['bug_sr_ann'], 'Exhibit 10 (simulated separately)'),
    ('Inflation from the timing error', '=B28/B5-1', c['bug_sr_ann'] / c['sr_best_ann'] - 1, 'Conclusion: more than 40%'),
]
for i, (q, xl, py, where) in enumerate(items):
    r = 5 + i
    put(ws, r, 1, q)
    put(ws, r, 2, xl, f_in if not str(xl).startswith('=') else f_body, '0.000000')
    put(ws, r, 3, py, f_in, '0.000000')
    put(ws, r, 4, f'=B{r}-C{r}', fmt='0.0E+00')
    put(ws, r, 5, f'=IF(ABS(D{r})<1E-9,"OK","CHECK")')
    put(ws, r, 6, where)
# cluster Sharpe ratios
r0 = 5 + len(items) + 2
put(ws, r0, 1, 'Cluster Sharpe ratios at correlation 0.5 (annualized, equal-weighted cluster portfolios)', f_bold)
for k, v in enumerate(c['cluster_sr_base_ann']):
    put(ws, r0 + 1 + k, 1, f'Cluster {k + 1}'); put(ws, r0 + 1 + k, 2, v, f_in, '0.000000')
rr = r0 + 10
put(ws, rr, 1, 'Dispersion of the cluster Sharpe ratios, monthly (rule in the plan)')
put(ws, rr, 2, f'=STDEV(B{r0 + 1}:B{r0 + 8})/SQRT(12)', fmt='0.000000')
put(ws, rr, 3, c['sigma_clusters_m'], f_in, '0.000000')
put(ws, rr, 4, f'=B{rr}-C{rr}', fmt='0.0E+00'); put(ws, rr, 5, f'=IF(ABS(D{rr})<1E-9,"OK","CHECK")')
SIG_CL = f"Case_Summary!$B${rr}"

# ============================================================== DSR calculator
ws = sheet('DSR_Calculator', 'Equations 3 and 4 as live formulas: the deflated Sharpe ratio of the selected variant (Exhibit 9)',
           'Change any blue input and every hurdle and DSR recomputes. Hurdles are annualized. Python values from outputs/case.json for comparison.')
inputs = [('Monthly Sharpe ratio of the selected variant', '=Case_Summary!B16', '0.000000'),
          ('Months, T', '=Parameters!B6', '0'),
          ('Skewness (population)', c['skew'], '0.000000'),
          ('Kurtosis (population, non-excess)', c['kurt'], '0.000000'),
          ('Dispersion A: across the 240 trials, monthly', '=Case_Summary!B26', '0.000000'),
          ('Dispersion B: one trial under the null, monthly', '=Case_Summary!B27', '0.000000'),
          ('Dispersion across clusters, monthly', f'={SIG_CL}', '0.000000'),
          ('Firm threshold', 0.95, '0.00'),
          ('Euler-Mascheroni constant', f'={GAMMA}', '0.0000000000')]
for i, (lab_, v, fmt) in enumerate(inputs):
    put(ws, 4 + i, 1, lab_)
    cell = put(ws, 4 + i, 2, v, f_link if str(v).startswith('=') else f_in, fmt)
    if not str(v).startswith('='):
        cell.fill = fill_key
SR, TT, SK, KU, SA, SB, SC, TH, GA = ('$B$4', '$B$5', '$B$6', '$B$7', '$B$8', '$B$9', '$B$10', '$B$11', '$B$12')
den = f'SQRT(1-{SK}*{SR}+({KU}-1)/4*{SR}^2)'
def bracket(n):
    return f'IF({n}<2,0,(1-{GA})*NORMSINV(1-1/{n})+{GA}*NORMSINV(1-1/({n}*EXP(1))))'
hr = 15
header(ws, hr, ['Counting method', 'Effective trials', 'Hurdle A (ann.)', 'DSR A', 'Hurdle B (ann.)', 'DSR B',
                'Dispersion across the clusters at this cut (monthly)', 'Hurdle, clusters (ann.)', 'DSR, clusters',
                'DSR A (Python)', 'DSR B (Python)', 'DSR, clusters (Python)', 'Max |Diff|', 'Check'],
       [58, 11, 11, 9, 11, 9, 16, 12, 10, 11, 11, 12, 10, 8])
ws.freeze_panes = 'A16'
for i, row in enumerate(c['neff_table']):
    r = hr + 1 + i
    put(ws, r, 1, row['method']); put(ws, r, 2, row['n_eff'], f_in, '0.00')
    put(ws, r, 3, f'={SA}*{bracket(f"B{r}")}*SQRT(12)', fmt='0.0000')
    put(ws, r, 4, f'=NORMSDIST(({SR}-C{r}/SQRT(12))*SQRT({TT}-1)/{den})', fmt='0.0000')
    put(ws, r, 5, f'={SB}*{bracket(f"B{r}")}*SQRT(12)', fmt='0.0000')
    put(ws, r, 6, f'=NORMSDIST(({SR}-E{r}/SQRT(12))*SQRT({TT}-1)/{den})', fmt='0.0000')
    put(ws, r, 10, row['dsr_trials'], f_in, '0.0000'); put(ws, r, 11, row['dsr_null'], f_in, '0.0000')
    if row.get('dsr_clusters') is not None:
        if abs(row['sigma_clusters_m'] - c['sigma_clusters_m']) < 1e-15:
            put(ws, r, 7, f'={SC}', f_link, '0.000000')
        else:
            put(ws, r, 7, row['sigma_clusters_m'], f_in, '0.000000')
        put(ws, r, 8, f'=G{r}*{bracket(f"B{r}")}*SQRT(12)', fmt='0.0000')
        put(ws, r, 9, f'=NORMSDIST(({SR}-H{r}/SQRT(12))*SQRT({TT}-1)/{den})', fmt='0.0000')
        put(ws, r, 12, row['dsr_clusters'], f_in, '0.0000')
        put(ws, r, 13, f'=MAX(ABS(D{r}-J{r}),ABS(F{r}-K{r}),ABS(I{r}-L{r}))', fmt='0.0E+00')
    else:
        put(ws, r, 13, f'=MAX(ABS(D{r}-J{r}),ABS(F{r}-K{r}))', fmt='0.0E+00')
    put(ws, r, 14, f'=IF(M{r}<1E-6,"OK","CHECK")')
r = hr + len(c['neff_table']) + 2
put(ws, r, 1, 'Rule in the plan: 9 effective trials with the dispersion across the 8 clusters at correlation 0.5', f_bold)
put(ws, r, 2, 9, f_in, '0.00'); put(ws, r, 7, f'={SC}', f_link, '0.000000')
put(ws, r, 8, f'=G{r}*{bracket(f"B{r}")}*SQRT(12)', fmt='0.0000')
put(ws, r, 9, f'=NORMSDIST(({SR}-H{r}/SQRT(12))*SQRT({TT}-1)/{den})', fmt='0.0000')
put(ws, r, 12, c['plan_rule']['dsr'], f_in, '0.0000')
put(ws, r, 13, f'=ABS(I{r}-L{r})', fmt='0.0E+00'); put(ws, r, 14, f'=IF(M{r}<1E-6,"OK","CHECK")')
put(ws, r + 1, 1, 'Each cut has its own clusters, so the dispersion across clusters (column G) changes with the cut. '
                  'Columns A and B are the two dispersions reported in Exhibit 9.', f_note)
r += 2
put(ws, r, 1, 'Break-even effective trials for DSR = threshold (from Python; check: DSR at that count)', f_bold)
for k, (nm, key, col) in enumerate([('A: dispersion across trials', 'breakeven_N_trials', SA),
                                     ('B: one trial under the null', 'breakeven_N_null', SB),
                                     ('Dispersion across clusters', 'breakeven_N_clusters', SC)]):
    rr = r + 1 + k
    put(ws, rr, 1, nm); put(ws, rr, 2, c[key], f_in, '0.00')
    put(ws, rr, 4, f'=NORMSDIST(({SR}-{col}*{bracket(f"B{rr}")})*SQRT({TT}-1)/{den})', fmt='0.0000')
    put(ws, rr, 5, f'=IF(ABS(D{rr}-{TH})<1E-6,"OK","CHECK")')

# ============================================================== Exhibit 8 curves
ws = sheet('Ex8_DSR_Curves', 'Exhibit 8, Panel B: deflated Sharpe ratio versus the effective number of trials',
           'Columns B-D are Python outputs; columns E-G recompute them with the formulas of DSR_Calculator.')
header(ws, 4, ['Effective trials', 'DSR, clusters (Python)', 'DSR, A (Python)', 'DSR, B (Python)', 'DSR, clusters (Excel)',
               'DSR, A (Excel)', 'DSR, B (Excel)', 'Max |Diff|'], [12, 14, 14, 14, 14, 14, 14, 12])
cv = c['dsr_curves']
D = 'DSR_Calculator!'
den2 = f'SQRT(1-{D}$B$6*{D}$B$4+({D}$B$7-1)/4*{D}$B$4^2)'
def br2(n):
    return f'IF({n}<2,0,(1-{D}$B$12)*NORMSINV(1-1/{n})+{D}$B$12*NORMSINV(1-1/({n}*EXP(1))))'
for i in range(len(cv['N'])):
    r = 5 + i
    put(ws, r, 1, cv['N'][i], f_in, '0')
    put(ws, r, 2, cv['clusters'][i], f_in, '0.0000'); put(ws, r, 3, cv['trials'][i], f_in, '0.0000'); put(ws, r, 4, cv['null'][i], f_in, '0.0000')
    for j, s in zip((5, 6, 7), (f'{D}$B$10', f'{D}$B$8', f'{D}$B$9')):
        put(ws, r, j, f'=NORMSDIST(({D}$B$4-{s}*{br2(f"A{r}")})*SQRT({D}$B$5-1)/{den2})', fmt='0.0000')
    put(ws, r, 8, f'=MAX(ABS(E{r}-B{r}),ABS(F{r}-C{r}),ABS(G{r}-D{r}))', fmt='0.0E+00')
last = 4 + len(cv['N'])
put(ws, last + 2, 1, 'Largest difference', f_bold); put(ws, last + 2, 8, f'=MAX(H5:H{last})', fmt='0.0E+00')

# ============================================================== Reality check
ws = sheet('Reality_Check', "White's (2000) reality check and the resampled null maximum (10,000 draws; values from Python)",
           'Each trial is demeaned (no value under the null); months are drawn with replacement; the best monthly Sharpe ratio is recorded.')
header(ws, 4, ['Quantity', '260 simulated trials', '240 valid trials'], [64, 20, 20])
rc = c['reality_check']
items = [('Observed best monthly Sharpe ratio (selected variant)', c['sr_best_m'], c['sr_best_m']),
         ('Observed best, annualized', c['sr_best_ann'], c['sr_best_ann']),
         ('p-value: share of resampled maxima at or above the observed', rc['p_value'], rc['p_value_240']),
         ('Mean resampled maximum, annualized (the hurdle used for "resampling")', rc['null_max_mean_ann'], rc['null_max_mean_240_ann']),
         ('95th percentile of the resampled maximum, annualized', rc['null_max_q95_ann'], rc['null_max_q95_240_ann']),
         ('99th percentile of the resampled maximum, annualized', rc['null_max_q99_ann'], None),
         ('Average bootstrap SD of a single trial\'s monthly Sharpe ratio', rc['sd_single_trial_m'], rc['sd_single_trial_240_m']),
         ('N solving sigma x bracket(N) = mean maximum (max-matching), before adding the LLM family', None, rc['n_match_240'])]
for i, (q, a, b) in enumerate(items):
    put(ws, 5 + i, 1, q)
    if a is not None: put(ws, 5 + i, 2, a, f_in, '0.0000')
    if b is not None: put(ws, 5 + i, 3, b, f_in, '0.0000')
r = 5 + len(items) + 1
put(ws, r, 1, 'DSR with the mean resampled maximum (240 trials) as the hurdle', f_bold)
put(ws, r, 3, f'=NORMSDIST(({D}$B$4-C8/SQRT(12))*SQRT({D}$B$5-1)/{den2})', fmt='0.0000')
put(ws, r + 1, 1, 'Check: Equation 3 at the max-matching N with the bootstrap SD equals the mean maximum (annualized)')
put(ws, r + 1, 3, f'=C11*IF(C12<2,0,(1-{GAMMA})*NORMSINV(1-1/C12)+{GAMMA}*NORMSINV(1-1/(C12*EXP(1))))*SQRT(12)', fmt='0.0000')
put(ws, r + 1, 4, '=IF(ABS(C' + str(r + 1) + '-C8)<1E-6,"OK","CHECK")')

# ============================================================== LLM anonymization
ws = sheet('LLM_Anonymization', 'Exhibit 10, Panel B: the 20 LLM-scored trials (annualized Sharpe ratios)',
           'In the simulation, anonymization removes exactly the built-in memory component; real anonymization also removes legitimate context.')
header(ws, 4, ['Variant', 'True SR', 'Development SR, original text', 'Development SR, anonymized', 'Change', 'Holdout SR'],
       [9, 10, 16, 16, 12, 12])
llm = [t for t in c['trials'] if t['family'] == 9]
for i, t in enumerate(llm):
    r = 5 + i
    put(ws, r, 1, i + 1); put(ws, r, 2, t['true_sr_ann'], f_in, '0.0000'); put(ws, r, 3, t['sr_dev_ann'], f_in, '0.0000')
    put(ws, r, 4, t['sr_dev_anonymized_ann'], f_in, '0.0000'); put(ws, r, 5, f'=D{r}-C{r}', fmt='0.0000'); put(ws, r, 6, t['sr_holdout_ann'], f_in, '0.0000')
r = 5 + len(llm) + 1
for k, (nm, col) in enumerate([('Median', 'MEDIAN'), ('Mean', 'AVERAGE'), ('Maximum', 'MAX')]):
    put(ws, r + k, 1, nm, f_bold)
    for j in (2, 3, 4, 5, 6):
        L = get_column_letter(j)
        put(ws, r + k, j, f'={col}({L}5:{L}{4 + len(llm)})', fmt='0.0000')

# ============================================================== Exhibit 15
base = lab['Base case']; P = base['meta']['P']
ws = sheet('Ex15_Lab_Base', 'Exhibit 15: planted-signal laboratory, base case (3,000 projects)',
           'Counts are Python outputs (blue). Measures are recomputed with formulas and compared with Python. C_all counts every trial (supplement only).')
put(ws, 3, 1, 'Projects'); put(ws, 3, 2, P, f_in, '#,##0')
put(ws, 3, 3, 'Projects with a real signal'); put(ws, 3, 4, base['meta']['real'], f_in, '#,##0')
header(ws, 5, ['Rule', 'Adopted', 'False adoptions', 'True adoptions', 'Share false', 'SE', 'Real signals found', 'SE',
               'False per 100', 'True per 100', 'Adoption rate', 'Live SR (Python)', 'Share false (Python)',
               'Found (Python)', 'Max |Diff|', 'Check'], [8, 9, 10, 10, 10, 8, 11, 8, 10, 10, 10, 11, 11, 11, 10, 8])
for i, rname in enumerate(['A', 'B', 'C', 'D', 'C_all']):
    x = base[rname]; r = 6 + i
    put(ws, r, 1, rname); put(ws, r, 2, x['adopted'], f_in); put(ws, r, 3, x['false'], f_in); put(ws, r, 4, x['true'], f_in)
    put(ws, r, 5, f'=IF(B{r}>0,C{r}/B{r},"")', fmt='0.000'); put(ws, r, 6, f'=IF(B{r}>0,SQRT(E{r}*(1-E{r})/B{r}),"")', fmt='0.000')
    put(ws, r, 7, f'=D{r}/$D$3', fmt='0.000'); put(ws, r, 8, f'=SQRT(G{r}*(1-G{r})/$D$3)', fmt='0.000')
    put(ws, r, 9, f'=100*C{r}/$B$3', fmt='0.0'); put(ws, r, 10, f'=100*D{r}/$B$3', fmt='0.0'); put(ws, r, 11, f'=B{r}/$B$3', fmt='0.000')
    put(ws, r, 12, x['live_sr'] if x['adopted'] else None, f_in, '0.000')
    put(ws, r, 13, x['false_share'] if x['adopted'] else None, f_in, '0.000'); put(ws, r, 14, x['discovery_rate'], f_in, '0.000')
    if x['adopted']:
        put(ws, r, 15, f'=MAX(ABS(E{r}-M{r}),ABS(G{r}-N{r}))', fmt='0.0E+00'); put(ws, r, 16, f'=IF(O{r}<1E-9,"OK","CHECK")')
    else:
        put(ws, r, 15, f'=ABS(G{r}-N{r})', fmt='0.0E+00'); put(ws, r, 16, f'=IF(O{r}<1E-9,"OK","CHECK")')
r = 12
put(ws, r, 1, 'Derived numbers quoted in the article', f_bold)
der = [('Cut in false adoptions, Rule C versus Rule A', '=1-I8/I6', '0.0%'),
       ('Extra real signals found, Rule D versus Rule C', '=G9/G8-1', '0.0%'),
       ('Rule D real signals found relative to Rule B', '=G9/G7', '0.000'),
       ('Positive false discovery rate estimate = share false (pooled); FDR per project = false / projects', '=C8/$B$3', '0.000')]
for k, (nm, f, fmt) in enumerate(der):
    put(ws, r + 1 + k, 1, nm); put(ws, r + 1 + k, 5, f, fmt=fmt)

# ============================================================== Exhibit 16
ws = sheet('Ex16_Lab_Sensitivity', 'Exhibit 16: sensitivity of the laboratory results (all scenarios use the same random draws)',
           'Long table: counts from Python (blue) and measures by formula. Printed table below it links to the long table.')
header(ws, 4, ['Scenario', 'Rule', 'Projects', 'Real projects', 'Adopted', 'False', 'True', 'Share false', 'Real signals found',
               'False per 100', 'Share false (Python)', 'Found (Python)', 'Max |Diff|', 'Check', 'Mean clusters',
               'Cluster SR dispersion (monthly)'], [40, 6, 9, 10, 9, 8, 8, 10, 11, 10, 11, 11, 10, 7, 10, 13])
pos = {}
r = 5
for scen, v in lab.items():
    for rname in ['A', 'B', 'C', 'D']:
        x = v[rname]
        put(ws, r, 1, scen); put(ws, r, 2, rname); put(ws, r, 3, v['meta']['P'], f_in); put(ws, r, 4, v['meta']['real'], f_in)
        put(ws, r, 5, x['adopted'], f_in); put(ws, r, 6, x['false'], f_in); put(ws, r, 7, x['true'], f_in)
        put(ws, r, 8, f'=F{r}/E{r}', fmt='0.000'); put(ws, r, 9, f'=G{r}/D{r}', fmt='0.000'); put(ws, r, 10, f'=100*F{r}/C{r}', fmt='0.0')
        put(ws, r, 11, x['false_share'], f_in, '0.000'); put(ws, r, 12, x['discovery_rate'], f_in, '0.000')
        put(ws, r, 13, f'=MAX(ABS(H{r}-K{r}),ABS(I{r}-L{r}))', fmt='0.0E+00'); put(ws, r, 14, f'=IF(M{r}<1E-9,"OK","CHECK")')
        put(ws, r, 15, v['meta']['mean_clusters'], f_in, '0.0')
        if v['meta'].get('mean_cluster_sr_dispersion_m') is not None:
            put(ws, r, 16, v['meta']['mean_cluster_sr_dispersion_m'], f_in, '0.0000')
        pos[(scen, rname)] = r
        r += 1
r += 2
put(ws, r, 1, 'Exhibit 16 as printed (rounded to two decimals)', f_bold)
r += 1
for j, h in enumerate(['Scenario', 'False A', 'False B', 'False C', 'False D', 'Found A', 'Found B', 'Found C', 'Found D'], start=1):
    cell = ws.cell(row=r, column=j, value=h); cell.font = f_head; cell.fill = fill_head
for scen in lab:
    r += 1
    put(ws, r, 1, scen)
    for k, rname in enumerate('ABCD'):
        put(ws, r, 2 + k, f'=ROUND(H{pos[(scen, rname)]},2)', fmt='0.00')
        put(ws, r, 6 + k, f'=ROUND(I{pos[(scen, rname)]},2)', fmt='0.00')

# ============================================================== Number checks
ws = sheet('Number_Check', 'Automated checks of every simulation-based number quoted in the manuscript (check_numbers.py)',
           f'{sum(ch["found"] == "True" for ch in checks)} of {len(checks)} checks passed.')
header(ws, 4, ['Check', 'Value from the outputs', 'Text quoted in the manuscript', 'Context words', 'Passed'], [62, 24, 18, 40, 8])
for i, ch in enumerate(checks):
    r = 5 + i
    put(ws, r, 1, ch['check']); put(ws, r, 2, ch['value']); put(ws, r, 3, ch['quoted']); put(ws, r, 4, ch['context']); put(ws, r, 5, ch['found'])

for wsx in wb.worksheets:
    for row in wsx.iter_rows():
        for cell in row:
            if cell.font is None or cell.font.name != F:
                cell.font = Font(name=F, size=cell.font.size if cell.font and cell.font.size else 10,
                                 bold=cell.font.bold if cell.font else False, color=cell.font.color if cell.font else None)
wb.save(OUT)
print('saved', OUT)
