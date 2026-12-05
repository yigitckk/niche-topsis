"""MCDM methods on a small decision matrix X (n alternatives x m criteria).

kinds[j] = +1 for benefit criteria, -1 for cost criteria. Weights sum to 1.
All functions return a score where HIGHER is better (VIKOR's Q is negated).
"""
import numpy as np


def topsis(X, w, kinds):
    """TOPSIS with vector normalisation. Returns closeness coefficient C in [0, 1]."""
    X = np.asarray(X, float)
    R = X / np.sqrt((X ** 2).sum(axis=0))
    V = R * np.asarray(w, float)
    ideal = np.where(kinds > 0, V.max(axis=0), V.min(axis=0))
    anti = np.where(kinds > 0, V.min(axis=0), V.max(axis=0))
    d_plus = np.sqrt(((V - ideal) ** 2).sum(axis=1))
    d_minus = np.sqrt(((V - anti) ** 2).sum(axis=1))
    return d_minus / (d_plus + d_minus)


def topsis_batch(X, W, kinds):
    """TOPSIS for many weight vectors at once. W: (s, m). Returns (s, n)."""
    X = np.asarray(X, float)
    R = X / np.sqrt((X ** 2).sum(axis=0))           # (n, m)
    V = R[None, :, :] * W[:, None, :]                # (s, n, m)
    hi, lo = V.max(axis=1), V.min(axis=1)            # (s, m)
    ideal = np.where(kinds > 0, hi, lo)
    anti = np.where(kinds > 0, lo, hi)
    dp = np.sqrt(((V - ideal[:, None, :]) ** 2).sum(axis=2))
    dm = np.sqrt(((V - anti[:, None, :]) ** 2).sum(axis=2))
    return dm / (dp + dm)


def wsm(X, w, kinds, lo=1.0, hi=5.0):
    """Weighted sum on the fixed 1-5 scale: (x-1)/4, cost criteria flipped. In [0, 1]."""
    X = np.asarray(X, float)
    U = (X - lo) / (hi - lo)
    U = np.where(kinds > 0, U, 1 - U)
    return U @ np.asarray(w, float)


def vikor(X, w, kinds, v=0.5):
    """VIKOR. Returns (-Q, S, R, Q). Lower Q is better, so -Q is returned first."""
    X = np.asarray(X, float)
    best = np.where(kinds > 0, X.max(axis=0), X.min(axis=0))
    worst = np.where(kinds > 0, X.min(axis=0), X.max(axis=0))
    span = np.where(best != worst, best - worst, 1.0)
    D = np.asarray(w, float) * (best - X) / span      # regret per criterion, >= 0
    S, R = D.sum(axis=1), D.max(axis=1)
    sS = (S.max() - S.min()) or 1.0
    sR = (R.max() - R.min()) or 1.0
    Q = v * (S - S.min()) / sS + (1 - v) * (R - R.min()) / sR
    return -Q, S, R, Q


def vikor_conditions(Q, S, R):
    """VIKOR acceptance checks for the Q-best alternative (Opricovic & Tzeng 2004)."""
    n = len(Q)
    order = np.argsort(Q)
    a1, a2 = order[0], order[1]
    dq = 1 / (n - 1)
    c1 = (Q[a2] - Q[a1]) >= dq
    c2 = (S[a1] == S.min()) or (R[a1] == R.min())
    compromise = [int(a1)]
    if not c1:
        compromise = [int(i) for i in order if Q[i] - Q[a1] < dq]
    return {"acceptable_advantage": bool(c1), "acceptable_stability": bool(c2),
            "compromise_set": compromise}


def promethee2(X, w, kinds, p=2.0):
    """PROMETHEE II net flow with a linear (V-shape) preference function, q=0, p on the 1-5 scale."""
    X = np.asarray(X, float)
    D = (X[:, None, :] - X[None, :, :]) * kinds        # d_j(a,b), oriented so >0 is better for a
    P = np.clip(D / p, 0, 1)
    pi = P @ np.asarray(w, float)                      # (n, n)
    n = len(X)
    phi_plus = pi.sum(axis=1) / (n - 1)
    phi_minus = pi.sum(axis=0) / (n - 1)
    return phi_plus - phi_minus


METHODS = {
    "TOPSIS": lambda X, w, k: topsis(X, w, k),
    "Weighted sum": lambda X, w, k: wsm(X, w, k),
    "VIKOR (v=0.5)": lambda X, w, k: vikor(X, w, k)[0],
    "PROMETHEE II": lambda X, w, k: promethee2(X, w, k),
}


def ranks(score):
    """Rank 1 = best (higher score). Ties broken by order of appearance."""
    order = np.argsort(-np.asarray(score), kind="stable")
    r = np.empty(len(score), int)
    r[order] = np.arange(1, len(score) + 1)
    return r
