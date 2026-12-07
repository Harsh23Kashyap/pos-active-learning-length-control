"""Token-budgeted sentence selection for a CRF POS tagger (fresh reimplementation of the paper's described loop)."""
import random
from collections import Counter

import numpy as np
import sklearn_crfsuite
from sklearn.metrics import precision_recall_fscore_support

SHORT_MAX_LEN = 15
CRF_PARAMS = dict(algorithm="lbfgs", c1=0.25, c2=0.3, max_iterations=100, all_possible_transitions=True)


def read_conllu(path):
    sents, cur = [], []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                if cur:
                    sents.append(cur)
                cur = []
            elif not line.startswith("#"):
                cols = line.split("\t")
                if cols[0].isdigit():
                    cur.append((cols[1], cols[3]))
    if cur:
        sents.append(cur)
    return sents


def _word_feats(word, prefix):
    feats = {
        prefix + "word": word,
        prefix + "lower": word.lower(),
        prefix + "len": len(word),
        prefix + "isdigit": word.isdigit(),
        prefix + "ispunct": all(not c.isalnum() for c in word),
        prefix + "istitle": word.istitle(),
    }
    for k in (2, 3, 4):
        feats[f"{prefix}pre{k}"] = word[:k]
        feats[f"{prefix}suf{k}"] = word[-k:]
    return feats


def sent_features(words):
    out = []
    n = len(words)
    for i, w in enumerate(words):
        f = {"bias": 1.0}
        f.update(_word_feats(w, ""))
        for off in (-2, -1, 1, 2):
            j = i + off
            if 0 <= j < n:
                f.update(_word_feats(words[j], f"{off:+d}:"))
        if i == 0:
            f["BOS"] = True
        if i == n - 1:
            f["EOS"] = True
        out.append(f)
    return out


def ntok(sents):
    return sum(len(s) for s in sents)


def train(sents):
    crf = sklearn_crfsuite.CRF(**CRF_PARAMS)
    crf.fit([sent_features([w for w, _ in s]) for s in sents], [[t for _, t in s] for s in sents])
    return crf


def evaluate(crf, sents):
    """Return corpus weighted F1 (per-tag F1 weighted by test support) and the mean of per-sentence weighted F1."""
    gold = [[t for _, t in s] for s in sents]
    pred = crf.predict([sent_features([w for w, _ in s]) for s in sents])
    flat_g = [t for s in gold for t in s]
    flat_p = [t for s in pred for t in s]
    corpus = precision_recall_fscore_support(flat_g, flat_p, average="weighted", zero_division=0)[2]
    per_sent = [precision_recall_fscore_support(g, p, average="weighted", zero_division=0)[2] for g, p in zip(gold, pred)]
    acc = float(np.mean([a == b for a, b in zip(flat_g, flat_p)]))
    return {"corpus_weighted_f1": float(corpus), "sentence_mean_f1": float(np.mean(per_sent)), "accuracy": acc}


def initial_split(pool, seed, size=1000):
    idx = list(range(len(pool)))
    random.Random(seed).shuffle(idx)
    chosen, total = [], 0
    for i in idx:
        if total >= size:
            break
        chosen.append(i)
        total += len(pool[i])
    return chosen


def confidence(crf, sents):
    """Mean over tokens of the marginal probability of the predicted tag, one value per sentence."""
    X = [sent_features([w for w, _ in s]) for s in sents]
    preds = crf.predict(X)
    margs = crf.predict_marginals(X)
    return [float(np.mean([m[p] for m, p in zip(ms, ps)])) for ms, ps in zip(margs, preds)]


def novelty(train_sents, sents):
    """Fraction of a sentence's tokens whose lowercase form is absent from the training vocabulary."""
    vocab = {w.lower() for s in train_sents for w, _ in s}
    return [float(np.mean([w.lower() not in vocab for w, _ in s])) for s in sents]


def take_until(order, pool, step):
    chosen, total = [], 0
    for i in order:
        if total >= step:
            break
        chosen.append(i)
        total += len(pool[i])
    return chosen


def select(method, crf, pool, labelled, unlabelled, step, rng):
    cand = list(unlabelled)
    if method == "random":
        rng.shuffle(cand)
        order = cand
    elif method == "al":
        conf = confidence(crf, [pool[i] for i in cand])
        order = [cand[k] for k in np.argsort(conf, kind="stable")]
    elif method == "short":
        rng.shuffle(cand)
        order = [i for i in cand if len(pool[i]) <= SHORT_MAX_LEN] + [i for i in cand if len(pool[i]) > SHORT_MAX_LEN]
    elif method == "novelty":
        nov = novelty([pool[i] for i in labelled], [pool[i] for i in cand])
        order = [cand[k] for k in np.argsort(-np.asarray(nov), kind="stable")]
    else:
        raise ValueError(method)
    return take_until(order, pool, step)


def trajectory(method, pool, evalset, seed, rounds, init_size=1000, step=500):
    """Yield one record per round: tokens labelled, sentences labelled, metrics on evalset, selection stats."""
    labelled = initial_split(pool, seed, init_size)
    unlabelled = sorted(set(range(len(pool))) - set(labelled))
    rng = random.Random(seed * 1000 + 7)
    for r in range(rounds + 1):
        crf = train([pool[i] for i in labelled])
        rec = {"method": method, "seed": seed, "round": r, "tokens": ntok([pool[i] for i in labelled]),
               "sentences": len(labelled)}
        rec.update(evaluate(crf, evalset))
        if r == rounds:
            yield rec
            break
        new = select(method, crf, pool, labelled, unlabelled, step, rng)
        added = [pool[i] for i in new]
        rec["added_mean_len"] = float(np.mean([len(s) for s in added]))
        rec["added_novel_rate"] = float(np.mean(novelty([pool[i] for i in labelled], added)))
        yield rec
        labelled = labelled + new
        chosen = set(new)
        unlabelled = [i for i in unlabelled if i not in chosen]
