"""Inequality and heavy-tail fits for per-user activity.

Tail fits follow Clauset, Shalizi and Newman (2009), SIAM Review 51(4),
661-703, through the ``powerlaw`` package (Alstott, Bullmore and Plenz
2014): a discrete power law is fitted above an x_min chosen by the
Kolmogorov-Smirnov distance, then compared by likelihood ratio with a
lognormal, a truncated power law and an exponential.
"""

import numpy as np
import powerlaw


def gini(values):
    """Return the Gini coefficient of non-negative values."""
    x = np.sort(np.asarray(values, dtype=float))
    n = x.size
    if n == 0 or x.sum() == 0:
        return 0.0
    ranks = np.arange(1, n + 1)
    return float(2 * (ranks * x).sum() / (n * x.sum()) - (n + 1) / n)


def gini_interval(values, n_boot=200, seed=0, level=0.95):
    """Return the Gini coefficient and a bootstrap interval."""
    rng = np.random.default_rng(seed)
    x = np.asarray(values)
    boots = [
        gini(rng.choice(x, size=x.size, replace=True)) for _ in range(n_boot)
    ]
    tail = (1 - level) / 2
    low, high = np.quantile(boots, [tail, 1 - tail])
    return gini(x), float(low), float(high)


def top_share(values, share):
    """Return the share of the total held by the top ``share``."""
    x = np.sort(np.asarray(values, dtype=float))[::-1]
    count = max(1, round(share * x.size))
    return float(x[:count].sum() / x.sum())


def fit_tail(values):
    """Fit a discrete power law and compare it with three alternatives.

    Returns
    -------
    dict
        ``xmin``, ``alpha``, ``alpha_se``, ``n_tail`` and, for each
        alternative, the log-likelihood ratio R (positive favours the
        power law) and its p-value.
    """
    fit = powerlaw.Fit(np.asarray(values), discrete=True, verbose=0)
    out = {
        "xmin": float(fit.power_law.xmin),
        "alpha": float(fit.power_law.alpha),
        "alpha_se": float(fit.power_law.standard_err),
        "n_tail": int((np.asarray(values) >= fit.power_law.xmin).sum()),
    }
    for other in ("lognormal", "truncated_power_law", "exponential"):
        ratio, p = fit.distribution_compare(
            "power_law", other, normalized_ratio=True
        )
        out[f"R_vs_{other}"] = float(ratio)
        out[f"p_vs_{other}"] = float(p)
    return out
