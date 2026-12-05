"""Weight and score sensitivity for TOPSIS."""
import numpy as np

from .methods import topsis, topsis_batch, ranks


def rank_acceptability(X, kinds, W):
    """For weight samples W (s, m): share of samples each alternative ranks 1st, top-3, and mean rank."""
    C = topsis_batch(X, W, kinds)                    # (s, n)
    order = np.argsort(-C, axis=1, kind="stable")
    R = np.empty_like(order)
    rows = np.arange(len(W))[:, None]
    R[rows, order] = np.arange(1, X.shape[0] + 1)[None, :]
    return {
        "p_first": (R == 1).mean(axis=0),
        "p_top3": (R <= 3).mean(axis=0),
        "mean_rank": R.mean(axis=0),
        "rank_matrix": np.stack([(R == k).mean(axis=0) for k in range(1, X.shape[0] + 1)], axis=1),
    }


def dirichlet_weights(rng, m, s, alpha=None):
    alpha = np.ones(m) if alpha is None else np.asarray(alpha, float)
    return rng.dirichlet(alpha, size=s)


def perturb_scores(rng, X, s, p=0.25, lo=1, hi=5):
    """Each cell moves -1 with prob p, +1 with prob p, else stays; clipped to [lo, hi]."""
    u = rng.random((s,) + X.shape)
    step = np.where(u < p, -1, np.where(u > 1 - p, 1, 0))
    return np.clip(X[None] + step, lo, hi)


def acceptability_with_score_noise(rng, X, kinds, W, p=0.25):
    """Rank-1 / top-3 shares when both weights (rows of W) and scores (+-1 noise) vary."""
    s, n = len(W), X.shape[0]
    Xs = perturb_scores(rng, X, s, p)
    first = np.zeros(n)
    top3 = np.zeros(n)
    for i in range(s):
        r = ranks(topsis(Xs[i], W[i], kinds))
        first += (r == 1)
        top3 += (r <= 3)
    return first / s, top3 / s


def stability_intervals(X, kinds, w, grid=2001):
    """One-at-a-time weight stability of the current #1.

    Criterion j's weight is set to t in [0, 1]; the others keep their relative
    proportions and share 1 - t. Returns, per criterion, the interval of t
    (containing the current w_j) over which the #1 alternative does not change,
    and who takes over just outside it.
    """
    w = np.asarray(w, float)
    top = int(np.argmax(topsis(X, w, kinds)))
    ts = np.linspace(0, 0.999, grid)   # t = 1 leaves a single criterion and creates exact ties
    out = []
    for j in range(len(w)):
        rest = np.delete(w, j)
        winners = []
        for t in ts:
            wt = np.insert(rest / rest.sum() * (1 - t), j, t)
            winners.append(int(np.argmax(topsis(X, wt, kinds))))
        winners = np.array(winners)
        k = int(np.argmin(np.abs(ts - w[j])))
        lo = k
        while lo > 0 and winners[lo - 1] == top:
            lo -= 1
        hi = k
        while hi < grid - 1 and winners[hi + 1] == top:
            hi += 1
        out.append({
            "criterion_index": j,
            "w": float(w[j]),
            "lo": float(ts[lo]), "hi": float(ts[hi]),
            "below": int(winners[lo - 1]) if lo > 0 else None,
            "above": int(winners[hi + 1]) if hi < grid - 1 else None,
            "winners": winners,
            "ts": ts,
        })
    return top, out


def rank_reversal(X, kinds, w, ids, X_extra=None, ids_extra=None):
    """Remove each alternative (and optionally add extras); report pairs among the
    remaining/original alternatives whose relative order flips."""
    base = ranks(topsis(X, w, kinds))
    res = []

    def flips(sub_ids, sub_rank):
        pos = {a: r for a, r in zip(sub_ids, sub_rank)}
        common = [a for a in ids if a in pos]
        bad = []
        for i, a in enumerate(common):
            for b in common[i + 1:]:
                ia, ib = ids.index(a), ids.index(b)
                if np.sign(base[ia] - base[ib]) != np.sign(pos[a] - pos[b]):
                    bad.append((a, b))
        return bad

    for k, a in enumerate(ids):
        keep = [i for i in range(len(ids)) if i != k]
        r = ranks(topsis(X[keep], w, kinds))
        res.append({"change": f"remove {a}", "flips": flips([ids[i] for i in keep], r)})
    if X_extra is not None:
        for e in range(len(ids_extra)):
            Xa = np.vstack([X, X_extra[e:e + 1]])
            r = ranks(topsis(Xa, w, kinds))
            res.append({"change": f"add {ids_extra[e]}", "flips": flips(ids + [ids_extra[e]], r)})
        Xa = np.vstack([X, X_extra])
        r = ranks(topsis(Xa, w, kinds))
        res.append({"change": "add " + " + ".join(ids_extra), "flips": flips(ids + list(ids_extra), r)})
    return res
