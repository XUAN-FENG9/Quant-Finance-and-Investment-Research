"""Write the main outputs as CSV files (read by the workbook and by any spreadsheet)."""
import csv, json

c = json.load(open('outputs/case.json'))
m = json.load(open('outputs/max_sharpe.json'))
lab = json.load(open('outputs/lab.json'))


def write(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


# Exhibit 7
write('outputs/exhibit7_max_sharpe.csv',
      ['N', 'searches', 'best_SR_mean_independent', 'p10', 'p90', 'best_SR_mean_correlated_0.6',
       'holdout_SR_mean', 'holdout_SR_se', 'equation3', 'exact_expected_max'],
      [[m['N'][i], m['reps'][i], m['ind_mean'][i], m['ind_p10'][i], m['ind_p90'][i], m['cor_mean'][i],
        m['oos_mean'][i], m['oos_se'][i], m['theory'][i], m['theory_exact'][i]] for i in range(len(m['N']))])
# trials of the simulated project (Exhibits 6, 8, 10)
write('outputs/case_trials.csv',
      ['index', 'family', 'family_name', 'hold_days', 'weighting', 'universe', 'true_SR_ann', 'dev_SR_ann',
       'dev_SR_anonymized_ann', 'holdout_SR_ann', 'cluster_at_rho_0.5', 'status'],
      [[t['index'], t['family'], t['family_name'], t['hold_days'], t['weighting'], t['universe'], t['true_sr_ann'],
        t['sr_dev_ann'], t.get('sr_dev_anonymized_ann'), t['sr_holdout_ann'], t['cluster_rho05'], t['status']]
       for t in c['trials']])
# Exhibit 9
write('outputs/exhibit9_neff.csv',
      ['method', 'effective_trials', 'note', 'hurdle_ann_A_trial_dispersion', 'DSR_A', 'hurdle_ann_B_single_trial_dispersion',
       'DSR_B', 'cluster_SR_dispersion_monthly', 'hurdle_ann_cluster_dispersion', 'DSR_cluster_dispersion'],
      [[r['method'], r['n_eff'], r['note'], r['sr0_ann_trials'], r['dsr_trials'], r['sr0_ann_null'], r['dsr_null'],
        r.get('sigma_clusters_m'), r.get('sr0_ann_clusters'), r.get('dsr_clusters')] for r in c['neff_table']])
# Exhibit 8, Panel B
cv = c['dsr_curves']
write('outputs/exhibit8_dsr_curves.csv', ['N', 'DSR_cluster_dispersion', 'DSR_trial_dispersion', 'DSR_single_trial_dispersion'],
      [[cv['N'][i], cv['clusters'][i], cv['trials'][i], cv['null'][i]] for i in range(len(cv['N']))])
# Exhibits 15 and 16
rows = []
for scen, v in lab.items():
    for r in ['A', 'B', 'C', 'D', 'C_all']:
        x = v[r]
        rows.append([scen, r, x['adopted'], x['false'], x['true'], x['false_share'], x['false_share_se'], x['discovery_rate'],
                     x['discovery_rate_se'], x['fdr_per_project'], x['false_per_100'], x['true_per_100'], x['live_sr'],
                     x['live_sr_true'], x['live_sr_false'], x['false_share_project_level'], x['adopt_rate'],
                     v['meta']['real'], v['meta']['mean_clusters'], v['meta'].get('mean_cluster_sr_dispersion_m')])
write('outputs/exhibits15_16_laboratory.csv',
      ['scenario', 'rule', 'adopted', 'false_adoptions', 'true_adoptions', 'share_false', 'share_false_se', 'discovery_rate',
       'discovery_rate_se', 'false_per_project', 'false_per_100', 'true_per_100', 'live_SR', 'live_SR_true', 'live_SR_false',
       'share_false_project_level', 'adoption_rate', 'projects_with_real_signal', 'mean_clusters', 'mean_cluster_SR_dispersion_monthly'],
      rows)
print('CSV files written')
