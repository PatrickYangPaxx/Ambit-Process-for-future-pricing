import numpy as np

def kernel_g(t, nu, lam):
    return np.where(t > 0, t**(nu - 1) * np.exp(-lam * t), 0.0)