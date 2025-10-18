import pandas as pd
import numpy as np
from core.optimize import estimate_mu_cov, min_variance, max_sharpe

def test_estimate_mu_cov_shapes():
    rng = np.random.default_rng(0)
    X = pd.DataFrame(rng.normal(0, 0.01, size=(252, 4)), columns=list("ABCD"))
    mu, cov = estimate_mu_cov(X, periods_per_year=252)
    assert mu.shape == (4,)
    assert cov.shape == (4,4)
