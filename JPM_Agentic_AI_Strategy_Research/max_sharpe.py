"""Best in-sample Sharpe ratio versus the number of trials (manuscript Exhibit 7).

Every strategy has 180 months of independent standard normal returns
(true Sharpe ratio zero), followed by a 48-month holdout. For each number
of trials N, the simulation keeps the strategy with the highest in-sample
Sharpe ratio and records its in-sample and holdout values. A second set of
trials shares a common component with pairwise correlation 0.6.

All random draws come from one seed (20261129) in a fixed order, so the
output is the same in every run.
"""
import json
import numpy as np
from common import sharpe_m, expected_max_z, expected_max_z_exact, ANNUALIZE

SEED = 20261129
T, H = 180, 48
NS = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]
REPS_SMALL, REPS_LARGE = 4000, 1500          # searches per N (N <= 200, N > 200)
RHO = 0.6


def run():
    rng = np.random.default_rng(SEED)
    out = {k: [] for k in ['N', 'reps', 'ind_mean', 'ind_p10', 'ind_p90', 'cor_mean', 'oos_mean',
                           'oos_se', 'theory', 'theory_exact']}
    for N in NS:
        reps = REPS_SMALL if N <= 200 else REPS_LARGE
        mx, mxc, oos = [], [], []
        for _ in range(reps):
            x = rng.standard_normal((T + H, N))
            s = sharpe_m(x[:T]) * ANNUALIZE
            j = s.argmax()
            mx.append(s[j])
            oos.append(sharpe_m(x[T:, j]) * ANNUALIZE)
            c = np.sqrt(RHO) * rng.standard_normal((T, 1)) + np.sqrt(1 - RHO) * x[:T]
            mxc.append((sharpe_m(c) * ANNUALIZE).max())
        out['N'].append(N); out['reps'].append(reps)
        out['ind_mean'].append(float(np.mean(mx)))
        out['ind_p10'].append(float(np.percentile(mx, 10)))
        out['ind_p90'].append(float(np.percentile(mx, 90)))
        out['cor_mean'].append(float(np.mean(mxc)))
        out['oos_mean'].append(float(np.mean(oos)))
        out['oos_se'].append(float(np.std(oos, ddof=1) / np.sqrt(reps)))
        # Equation 3 in annualized units: sqrt(12) * (1/sqrt(T)) * bracket
        out['theory'].append(float(np.sqrt(12 / T) * expected_max_z(N)) if N > 1 else 0.0)
        out['theory_exact'].append(float(np.sqrt(12 / T) * expected_max_z_exact(N)) if N > 1 else 0.0)
    return out


if __name__ == '__main__':
    res = run()
    json.dump(res, open('outputs/max_sharpe.json', 'w'), indent=1)
    for k in ['N', 'ind_mean', 'theory', 'theory_exact', 'cor_mean', 'oos_mean']:
        print(k, [round(v, 3) if isinstance(v, float) else v for v in res[k]])
