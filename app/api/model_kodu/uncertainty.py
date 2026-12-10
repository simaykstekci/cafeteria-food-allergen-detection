import numpy as np

import config as C

RECOGNIZED, AMBIGUOUS, UNKNOWN = "taninan", "kararsiz", "taninamadi"


def is_other(cls_name):
    return cls_name.endswith("__diger")


def category_probs(p, classes):
    out = {c: 0.0 for c in C.CATEGORIES}
    for pi, name in zip(p, classes):
        out[C.category_of(name)] += float(pi)
    return out


def decide(p, classes, tau, pair_min, cat_tau=C.DEFAULT_CATEGORY_THRESHOLD, cat_override=None):
    p = np.asarray(p, dtype=float)
    order = np.argsort(-p)
    a, b = order[0], order[1]
    ca, cb = classes[a], classes[b]
    cprob = cat_override or category_probs(p, classes)
    best_cat = max(cprob, key=cprob.get)
    category = best_cat if cprob[best_cat] >= cat_tau else None

    top = [{"class": classes[i], "prob": round(float(p[i]), 4)} for i in order[:3]]
    if is_other(ca):
        return {"status": UNKNOWN, "category": category or C.category_of(ca),
                "category_prob": round(cprob.get(category or C.category_of(ca), 0.0), 4),
                "classes": [], "top": top}
    if p[a] >= tau:
        return {"status": RECOGNIZED, "category": C.category_of(ca),
                "category_prob": round(cprob[C.category_of(ca)], 4),
                "classes": [{"class": ca, "prob": round(float(p[a]), 4)}], "top": top}
    if (not is_other(cb)) and p[b] >= pair_min and p[a] + p[b] >= tau:
        same_cat = C.category_of(ca) == C.category_of(cb)
        cat = C.category_of(ca) if same_cat else category
        return {"status": AMBIGUOUS, "category": cat,
                "category_prob": round(cprob.get(cat, 0.0), 4) if cat else None,
                "classes": [{"class": ca, "prob": round(float(p[a]), 4)},
                            {"class": cb, "prob": round(float(p[b]), 4)}], "top": top}
    return {"status": UNKNOWN, "category": category,
            "category_prob": round(cprob[category], 4) if category else None,
            "classes": [], "top": top}


def decision_score(dec, true_cls):
    if is_other(true_cls):
        if dec["status"] == UNKNOWN:
            return 1.0 if dec["category"] == C.category_of(true_cls) else 0.5
        return 0.0
    names = [c["class"] for c in dec["classes"]]
    if dec["status"] == RECOGNIZED and names == [true_cls]:
        return 1.0
    if dec["status"] == AMBIGUOUS and true_cls in names:
        return 0.5
    return 0.0


def evaluate_decisions(P, y, classes, tau, pair_min, cat_tau=C.DEFAULT_CATEGORY_THRESHOLD):
    decs = [decide(p, classes, tau, pair_min, cat_tau) for p in P]
    true = [classes[i] for i in y]
    scores = np.array([decision_score(d, t) for d, t in zip(decs, true)])
    known = np.array([not is_other(t) for t in true])
    st = np.array([d["status"] for d in decs])
    rec_ok = np.array([d["status"] == RECOGNIZED and d["classes"][0]["class"] == t for d, t in zip(decs, true)])
    out = {
        "tau": tau, "pair_min": pair_min, "cat_tau": cat_tau,
        "mean_decision_score": float(scores.mean()),
        "known_recognized_correct": float(rec_ok[known].mean()) if known.any() else None,
        "known_ambiguous_rate": float((st[known] == AMBIGUOUS).mean()) if known.any() else None,
        "known_unknown_rate": float((st[known] == UNKNOWN).mean()) if known.any() else None,
        "accuracy_when_recognized": float(rec_ok[st == RECOGNIZED].mean()) if (st == RECOGNIZED).any() else None,
        "other_rejected_rate": float((st[~known] == UNKNOWN).mean()) if (~known).any() else None,
        "coverage": float((st == RECOGNIZED).mean()),
    }
    return out, decs


def choose_thresholds(P, y, classes, taus=None, pair_mins=None):
    taus = taus if taus is not None else np.round(np.arange(0.30, 0.96, 0.025), 3)
    pair_mins = pair_mins if pair_mins is not None else [0.10, 0.15, 0.20, 0.25, 0.30]
    curve, best = [], None
    for t in taus:
        for pm in pair_mins:
            if pm >= t:
                continue
            r, _ = evaluate_decisions(P, y, classes, float(t), float(pm))
            curve.append(r)
            if best is None or r["mean_decision_score"] > best["mean_decision_score"] + 1e-9 or (
                    abs(r["mean_decision_score"] - best["mean_decision_score"]) <= 1e-9 and t > best["tau"]):
                best = r
    return best, curve


def fit_temperature(logits, y, iters=300):
    logits = np.asarray(logits, dtype=np.float64)
    y = np.asarray(y)

    def nll(T):
        z = logits / T
        z = z - z.max(1, keepdims=True)
        logp = z - np.log(np.exp(z).sum(1, keepdims=True))
        return -logp[np.arange(len(y)), y].mean()

    grid = np.exp(np.linspace(np.log(0.25), np.log(8.0), iters))
    vals = [nll(T) for T in grid]
    return float(grid[int(np.argmin(vals))])


def softmax(logits, T=1.0):
    z = np.asarray(logits, dtype=np.float64) / T
    z = z - z.max(-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(-1, keepdims=True)
