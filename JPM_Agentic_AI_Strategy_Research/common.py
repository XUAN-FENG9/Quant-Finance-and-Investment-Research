"""Shared statistics for the online supplement.

"Agentic AI for Systematic Strategy Research: A Step-by-Step Tutorial from
Research Question to Investment Committee Memo" (The Journal of Portfolio
Management, special issue on agentic AI).

Everything here works on synthetic monthly returns. No market data are used.

Units. All Sharpe ratios inside the formulas are per period (monthly):
mean divided by standard deviation (ddof = 1). They are annualized by
multiplying by sqrt(12) only when reported. T is the number of monthly
returns. Kurtosis is the ordinary (non-excess) kurtosis, equal to 3 for a
normal distribution.
"""
import numpy as np
from scipy.stats import norm, skew, kurtosis
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from scipy.integrate import quad
from scipy.optimize import brentq

# Euler-Mascheroni constant to ten decimal places, as in the workbook.
EULER_GAMMA = 0.5772156649
ANNUALIZE = np.sqrt(12.0)


def sharpe_m(x, axis=0):
    """Monthly Sharpe ratio: sample mean / sample standard deviation (ddof=1)."""
    return x.mean(axis) / x.std(axis, ddof=1)


def expected_max_z(N):
    """Bracket of Equation 3 (Bailey and Lopez de Prado 2014).

    Approximate expected maximum of N independent standard normal draws.
    The approximation is defined for N >= 2. With N = 1 there is no
    selection, and the function returns 0, the exact value.
    """
    N = float(N)
    if N <= 1:
        return 0.0
    return (1 - EULER_GAMMA) * norm.ppf(1 - 1 / N) + EULER_GAMMA * norm.ppf(1 - 1 / (N * np.e))


def expected_max_z_exact(N):
    """Exact expected maximum of N iid standard normals by numerical integration.

    Used only to check the accuracy of the approximation in Equation 3.
    Works for non-integer N >= 1.
    """
    if N <= 1:
        return 0.0
    f = lambda z: z * N * norm.pdf(z) * norm.cdf(z) ** (N - 1)
    val, _ = quad(f, -12, 12, limit=400)
    return val


def neff_from_expected_max(target, sigma):
    """Invert Equation 3: the N whose expected maximum equals `target`.

    `target` and `sigma` must be in the same (monthly) units. Returns the
    real-valued N (>= 1) that solves sigma * expected_max_z(N) = target.
    """
    if target <= 0:
        return 1.0
    g = lambda n: sigma * expected_max_z(n) - target
    lo, hi = 1.000001, 1e9
    return brentq(g, lo, hi)


def psr(sr_m, sr0_m, T, skew_, kurt_):
    """Probabilistic Sharpe ratio, the core of Equation 4.

    Probability that the true monthly Sharpe ratio exceeds `sr0_m`, given an
    estimate `sr_m` from T monthly returns with skewness `skew_` and
    (non-excess) kurtosis `kurt_`. Assumes serially independent returns.
    Returns (probability, z-statistic).
    """
    denom = np.sqrt(1 - skew_ * sr_m + (kurt_ - 1) / 4.0 * sr_m ** 2)
    z = (sr_m - sr0_m) * np.sqrt(T - 1) / denom
    return norm.cdf(z), z


def deflated_sharpe(best_returns, n_eff, sigma_sr_m):
    """Deflated Sharpe ratio (Equation 4 with SR0 from Equation 3).

    best_returns : monthly returns of the selected strategy (1-D array)
    n_eff        : effective number of independent trials (>= 1)
    sigma_sr_m   : dispersion of the trials' monthly Sharpe ratio estimates
    Returns a dict with the hurdle SR0 (monthly and annualized), z and DSR.
    """
    s = sharpe_m(best_returns)
    g3 = skew(best_returns)
    g4 = kurtosis(best_returns, fisher=False)
    sr0 = sigma_sr_m * expected_max_z(n_eff)
    p, z = psr(s, sr0, len(best_returns), g3, g4)
    return dict(sr_m=s, sr_ann=s * ANNUALIZE, skew=g3, kurt=g4, sr0_m=sr0,
                sr0_ann=sr0 * ANNUALIZE, z=z, dsr=p)


def corr_distance(C):
    """Correlation distance sqrt((1 - rho) / 2), zero on the diagonal."""
    D = np.sqrt(np.clip(0.5 * (1 - C), 0, None))
    np.fill_diagonal(D, 0)
    return D


def cluster_trials(R, rho_star):
    """Average-linkage clustering of trials (columns of R).

    Two groups are joined while the average correlation distance between
    them is at most sqrt((1 - rho_star) / 2), the distance of a pair of
    trials with correlation rho_star. Returns integer labels.
    """
    C = np.corrcoef(R, rowvar=False)
    Z = linkage(squareform(corr_distance(C), checks=False), 'average')
    return fcluster(Z, t=np.sqrt(0.5 * (1 - rho_star)), criterion='distance')


def cluster_sharpes(R, labels):
    """Monthly Sharpe ratio of the equal-weighted portfolio of each cluster."""
    return np.array([sharpe_m(R[:, labels == c].mean(1)) for c in sorted(set(labels))])


def neff_nyholt(C):
    """Nyholt (2004): M_eff = 1 + (M - 1) * (1 - Var(lambda) / M)."""
    lam = np.linalg.eigvalsh(C)
    M = len(lam)
    var_lam = np.sum((lam - lam.mean()) ** 2) / (M - 1)
    return 1 + (M - 1) * (1 - var_lam / M)


def neff_li_ji(C):
    """Li and Ji (2005): M_eff = sum over eigenvalues of I(l >= 1) + (l - floor(l))."""
    lam = np.abs(np.linalg.eigvalsh(C))
    return float(np.sum((lam >= 1).astype(float) + (lam - np.floor(lam))))


def silhouette_clusters(R, k_range=range(2, 41)):
    """Number of clusters that maximizes the mean silhouette score.

    A data-driven choice of the cut, in the spirit of the clustering step in
    Lopez de Prado and Lewis (2019). Uses the same correlation distance and
    average linkage as cluster_trials.
    """
    from sklearn.metrics import silhouette_score
    C = np.corrcoef(R, rowvar=False)
    D = corr_distance(C)
    Z = linkage(squareform(D, checks=False), 'average')
    best_k, best_s = None, -1
    scores = {}
    for k in k_range:
        lab = fcluster(Z, t=k, criterion='maxclust')
        if len(set(lab)) < 2:
            continue
        s = silhouette_score(D, lab, metric='precomputed')
        scores[int(len(set(lab)))] = float(s)
        if s > best_s:
            best_k, best_s = len(set(lab)), s
    return best_k, best_s, scores


def bootstrap_null_max(R, B, rng, chunk=250):
    """Null distribution of the best Sharpe ratio across the columns of R.

    Each column is demeaned, which imposes the null hypothesis that no trial
    has a positive mean, and months are resampled with replacement (the
    simulated returns are serially independent; with real overlapping
    portfolios a block bootstrap should be used). This is a studentized
    version of White's (2000) reality check. Returns the B bootstrap maxima
    of the monthly Sharpe ratio and the average bootstrap standard deviation
    of a single trial's Sharpe ratio.
    """
    X = R - R.mean(0)
    T = X.shape[0]
    maxima = np.empty(B)
    sd_acc = np.zeros(X.shape[1]); s1 = np.zeros(X.shape[1]); s2 = np.zeros(X.shape[1])
    done = 0
    while done < B:
        b = min(chunk, B - done)
        idx = rng.integers(0, T, size=(b, T))
        Xb = X[idx]                       # b x T x N
        mu = Xb.mean(1)
        sd = Xb.std(1, ddof=1)
        srb = mu / sd                      # b x N
        maxima[done:done + b] = srb.max(1)
        s1 += srb.sum(0); s2 += (srb ** 2).sum(0)
        done += b
    var_each = s2 / B - (s1 / B) ** 2
    return maxima, float(np.mean(np.sqrt(var_each)))
