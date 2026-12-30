"""Offline audit. Run python audit.py [data-directory] [output-directory]."""
from collections import defaultdict, Counter
from pathlib import Path
import csv, sys
import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from records import decode
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / 'data'
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE / 'results'
OUT.mkdir(parents=True, exist_ok=True)
MODELS = ['deepseek', 'kimi', 'hy4']
NS = [400, 200, 400]
CONS = ['Equivalence', 'Strict order', 'Successor']
WDS = [['team', 'bus', 'class'], ['age', 'height', 'arrival'], ['race', 'floors', 'birthdays']]
KS = [1, 2, 3, 4, 5, 7]

def lines(path):
    with (ROOT / path).open() as f:
        for s in f:
            yield decode(s)


def write(name, rows):
    with (OUT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def interval(x):
    return np.quantile(x, [0.025, 0.975], axis=0)


def summary(center, samples):
    return f'{center:.2f} [{np.quantile(samples, 0.025):.2f}, {np.quantile(samples, 0.975):.2f}]'

# Recover signed distance and distractor position from the words in each prompt.
def extract():
    questions = {}
    shapes = {}
    t = np.full((400, 6), np.nan)
    for r in lines('questions.jsonl'):
        f, c, word = (r['w'], CONS.index(r['con']), r['word'])
        s = WDS[c].index(word)
        G = defaultdict(list)
        ordered = []
        for sentence in r['facts'].rstrip('.').split('. '):
            z = sentence.split()
            x, y = (z[0], z[2] if c == 0 else z[-1])
            if c == 2:
                x, y = (y, x)
            ordered.append(tuple(sorted([x, y])))
            G[x].append((y, 1))
            G[y].append((x, -1))
        assert len(G) == 40 and len(ordered) == 38 and (len(r['qs']) == 12)
        assert ordered == shapes.setdefault(f, ordered)
        for j, q in enumerate(r['qs']):
            k = q['k']
            assert k == KS[j // 2] and q['first'] == 1 - j % 2
            u, v = (q['gold'], q['wrong'])
            text, opts = q['q'].rstrip('?').split(': ')
            assert opts.split(' or ') == ([u, v] if q['first'] else [v, u])
            assert (u, v) == (r['qs'][j ^ 1]['gold'], r['qs'][j ^ 1]['wrong'])
            anchor = u if c == 1 else text.split()[-1]
            Q = [anchor]
            D = {anchor: (0, 0)}
            for a in Q:
                for b, sign in G[a]:
                    if b not in D:
                        Q.append(b)
                        D[b] = (D[a][0] + 1, D[a][1] + sign)
            assert len(D) == 20
            if c == 0:
                assert D[u][0] == k and v not in D
            if c == 1:
                assert D[v] == (k, k)
            if c == 2:
                assert D[u] == (k, k)
                offset = D[v][1] - k
                assert offset in (-1, 1) and D[v][0] == k + offset and ({v, u} in map(set, ordered))
                assert np.isnan(t[f, j // 2]) or t[f, j // 2] == offset
                t[f, j // 2] = offset
            key = (f, r['con'], word, j)
            assert key not in questions
            questions[key] = (c, s, j // 2, j % 2, u, v)
    assert len(questions) == 43200 and np.isfinite(t).all()
    answers = []
    for m, n in zip(MODELS, NS):
        A = np.full((n, 3, 3, 6, 2), np.nan)
        tokens = defaultdict(list)
        for a in lines(f'answers-{m}.jsonl'):
            key = tuple(a['id'])
            f = key[0]
            c, s, k, j, u, v = questions[key]
            assert f < n and np.isnan(A[f, c, s, k, j])
            assert a['a'] in (u, v) and a['think'] == 0
            A[f, c, s, k, j] = int(a['a'] == u)
            tokens[c].append(a['tok'])
        assert np.isfinite(A).all()
        print('PASS', m, 'complete and unique', A.size, 'mean tokens', [round(float(np.mean(tokens[c])), 1) for c in range(3)])
        answers.append(A)
    return (answers, t)


def variance(mu):
    # ... x constraint x wording x k. Compute population variances for the fixed panel.
    return (mu.mean(-2).var(-2), mu.var(-2).mean(-2))


def main():
    A, t = extract()
    B = 5000
    rng = np.random.default_rng(1407)
    # Worlds 0-199 shared with Kimi, 200-399 only on DeepSeek/HY4. Sample inside strata.
    rw = np.hstack([rng.multinomial(200, np.full(200, 1 / 200), B) for _ in range(2)])
    X = []
    Y = []
    near = []
    far = []
    Z = []
    R = []
    allscore = []
    for a, m, n in zip(A, MODELS, NS):
        scores = a.mean(-1) * 100
        means = scores.mean(0)
        boot = (rw[:, :n] @ scores.reshape(n, -1) / n).reshape(B, 3, 3, 6)
        X.append(means)
        Y.append(boot)
        near.append([np.nan] + [scores[t[:n, k] < 0, 2, :, k].mean() for k in range(1, 6)])
        far.append([scores[t[:n, k] > 0, 2, :, k].mean() for k in range(6)])
        Z.append((a[..., 0] != a[..., 1]).mean((0, 2)) * 100)
        R.append(a.prod(-1).mean((0, 2)) * 100)
        for c in range(3):
            for k, L in enumerate(KS):
                z = a[:, c, :, k, :]
                allscore.append(dict(model=m, task=CONS[c], facts=L, worlds=n, accuracy=z.mean() * 100, both_right=z.prod(-1).mean() * 100, changes_answer=(z[:, :, 0] != z[:, :, 1]).mean() * 100, both_wrong=(1 - z).prod(-1).mean() * 100, chose_first=(z[:, :, 0].mean() + 1 - z[:, :, 1].mean()) * 50))
        print(m, 'successor, one too near', np.round(near[-1], 1), 'one too far', np.round(far[-1], 1))
        print(m, 'change name on reversal by task', np.round(Z[-1], 1))
    write('option_order.csv', allscore)
    X = np.array(X)
    Y = np.array(Y)
    mean = X.mean(0).mean(1)
    boots = Y.mean(0).mean(2)
    lo, hi = interval(boots)
    print('Overall', np.round(mean, 2), '3 vs 4 facts, diff and CI')
    print('Equal weighted position changes', np.mean(Z, 0).round(1), 'both right', np.mean(R, 0).round(1))
    detail = []
    for c in range(3):
        print(CONS[c], summary(mean[c, 2] - mean[c, 3], boots[:, c, 2] - boots[:, c, 3]))
        for k, L in enumerate(KS):
            detail.append(dict(constraint=CONS[c], k=L, binary_depth=(L - 1).bit_length(), accuracy=mean[c, k], lower=lo[c, k], upper=hi[c, k], both_orders_correct=np.mean(R, 0)[c, k], name_changes=np.mean(Z, 0)[c, k]))
    write('accuracy.csv', detail)
    print('Successor 2 mean', np.mean(near, axis=0)[1], np.mean(far, axis=0)[1])
    split = []
    for k in range(1, 6):
        bh = []
        for i, n in enumerate(NS):
            a = A[i][:, 2, :, k, :].mean((1, 2)) * 100
            bh.append([rw[:, :n][:, t[:n, k] == d] @ a[t[:n, k] == d] / rw[:, :n][:, t[:n, k] == d].sum(1) for d in (-1, 1)])
        S = np.mean(bh, 0)
        diff = np.mean(near, axis=0)[k] - np.mean(far, axis=0)[k]
        print('Near minus far', KS[k], summary(diff, S[0] - S[1]))
        for i, m in enumerate(MODELS + ['Mean']):
            left = near[i][k] if i < 3 else np.mean(near, axis=0)[k]
            right = far[i][k] if i < 3 else np.mean(far, axis=0)[k]
            l, h = interval(np.subtract(*bh[i]) if i < 3 else S[0] - S[1])
            split.append(dict(model=m, k=KS[k], too_near=left, too_far=right, difference=left - right, lower=l, upper=h))
    write('successor.csv', split)
    b, w = variance(X)
    bb, ww = variance(Y)
    print('Between, within, by model', np.round(b, 1), np.round(w, 1))
    print('Across models', np.round(b.mean(0), 1), np.round(w.mean(0), 1))
    rows = []
    for m in range(4):
        label = (MODELS + ['Mean'])[m]
        u, v = (b[m], w[m]) if m < 3 else (b.mean(0), w.mean(0))
        ur, vr = (bb[m], ww[m]) if m < 3 else (bb.mean(0), ww.mean(0))
        for k in range(7):
            ii = [k] if k < 6 else [1, 2, 3, 4, 5]
            gap = u[ii].mean() - v[ii].mean()
            resamples = (ur[:, ii] - vr[:, ii]).mean(1)
            l, h = interval(resamples)
            rows.append(dict(model=label, k=KS[k] if k < 6 else 'inferred', between=u[ii].mean(), within=v[ii].mean(), ratio=u[ii].mean() / v[ii].mean(), difference=gap, lower=l, upper=h))
            if k == 6 or m == 3:
                print('Variance', label, rows[-1]['k'], round(u[ii].mean() / v[ii].mean(), 1), 'diff', summary(gap, resamples))
    write('variance.csv', rows)
    # All models on same prefix of 200, and normalization by direct accuracy.
    common = np.array([a[:200].mean((0, -1)) * 100 for a in A])
    print('Common 200:', common.mean((0, 2)).round(1))
    print('Kimi vs mean of others, Equivalence, common 200')
    S = np.stack([a[:200, 0].mean((1, 3)) * 100 for a in A])
    delta = S[1] - (S[0] + S[2]) / 2
    print(delta.mean(0).round(1), interval(rw[:, :200] @ delta / 200).round(1))
    for label, V in [('all', X), ('common 200', common), ('recall adjusted', (X - 50) / (X[..., :1] - 50)), ('deepseek+hy4', X[[0, 2]]), ('no successor', X[:, :2])]:
        Bm, Wm = variance(V)
        print(label, 'B/W', round(Bm[:, 1:].mean() / Wm[:, 1:].mean(), 2), 'excluding k2', round(Bm[:, 2:].mean() / Wm[:, 2:].mean(), 2))
    print('By constraint proportion of baseline signal', np.mean((X - 50) / (X[..., :1] - 50), (0, 2)).round(3))


if __name__ == '__main__':
    main()
