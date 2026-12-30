"""Compare propagation across three constraints and three wordings per constraint.
usage: experiment.py make WORLDS | run MODEL [WORLDS] | score | plot | average        (run needs FIREWORKS_API_KEY)"""
import json, os, random, sys, time, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from records import decode, encode, ORIGINAL

HERE = str(BASE / 'data')
RESULTS = str(BASE / 'results')

MODELS={'deepseek':'accounts/fireworks/models/deepseek-v4p1-flash-1214','kimi':'accounts/fireworks/models/kimi-k3','hy4':'accounts/fireworks/models/hy4-flash'}
N=20                                             # Each chain contains 20 people and 19 links.
FACTS={c:(1,2,3,4,5,7) for c in('Strict order','Equivalence','Successor')}
NAMES="""Alice Ben Claire David Emma Felix Grace Henry Ivy Jack Kate Liam Mia Noah Olivia Paul Rose Sam Theo Zoe Anna Blake Chloe Daniel Eva Finn George Hannah Isaac Julia Leo Maya Nick Oscar Peter Ruby Sara Tom Will Abby Adam Beth Carl Dean Ella Frank Gina Helen John Kara Max Nina Owen Ryan Simon Vera Amy Alex Brian Colin Eric Emily Jane Joe Laura Lucy Mark Nora Oliver Rachel Ravi Sofia Stella Tim Victor Wendy""".split()
WORDS={'Strict order':{'age':('{} is older than {}.','Who is older: {} or {}?'),
                'height':('{} is taller than {}.','Who is taller: {} or {}?'),
                'arrival':('{} arrived before {}.','Who arrived first: {} or {}?')},
       'Equivalence':{'class':('{} and {} are in the same class.','Who is in the same class as {}: {} or {}?'),
                     'team':('{} and {} are on the same team.','Who is on the same team as {}: {} or {}?'),
                     'bus':('{} and {} took the same bus.','Who took the same bus as {}: {} or {}?')},
       'Successor':{'race':('{} finished one place behind {}.','Who finished {} place{} behind {}: {} or {}?'),
                   'floors':('{} lives one floor above {}.','Who lives {} floor{} above {}: {} or {}?'),
                   'birthdays':('{} was born one day after {}.','Who was born {} day{} after {}: {} or {}?')}}
NUMBER={1:'one',2:'two',3:'three',4:'four',5:'five',7:'seven'}

def make(worlds):
    out = []
    for w in range(worlds):
        r = random.Random(w)
        v = r.sample(NAMES, 2 * N)
        A, B = (v[:N], v[N:])
        links = [(c[i], c[i + 1], r.random() < 0.5) for c in (A, B) for i in range(N - 1)]
        r.shuffle(links)
        # unused draws, keep worlds identical to the first run
        (r.randrange(39), r.choice((9, 10)), r.choice((-1, 0, 1)), r.choice((-1, 1)))
        o = random.Random(f"{ORIGINAL['Successor'].lower()} {w}")
        asks = defaultdict(list)
        # the pair is centred on the middle of the chain, at least 5 links from any end
        for k in FACTS['Strict order']:
            i = (N - 1 - k + r.randrange(2)) // 2 + r.choice((-1, 0, 1))
            a, b, c = (A[i], A[i + k], B[i + k])
            asks['Strict order'].append((k, (), a, b))
            asks['Equivalence'].append((k, (a,), b, c) if r.random() < 0.5 else (k, (b,), a, B[i]))
        # Alternate one step short and one past, except for a one-link target.
        for n, k in enumerate(FACTS['Successor']):
            i = (N - 2 - k + o.randrange(2)) // 2 + o.choice((-1, 0, 1))
            off = 1 if k == 1 or (w + n) % 2 else -1
            asks['Successor'].append((k, (NUMBER[k], 's' * (k > 1), A[i]), A[i + k], A[i + k + off]))
        for con, ws in WORDS.items():
            for word, t in ws.items():
                if con == 'Strict order':
                    f = [t[0].format(x, y) for x, y, _ in links]
                elif con == 'Equivalence':
                    f = [t[0].format(*((y, x) if z else (x, y))) for x, y, z in links]
                else:
                    f = [t[0].format(y, x) for x, y, _ in links]
                qs = [dict(k=k, first=first, gold=g, wrong=b, q=t[1].format(*who, *((g, b) if first else (b, g)))) for k, who, g, b in asks[con] for first in (1, 0)]
                out.append(dict(w=w, con=con, word=word, facts=' '.join(f), qs=qs))
    verify(out)
    with open(HERE + '/questions.jsonl', 'w') as f:
        f.writelines((encode(x) + '\n' for x in out))
    print(worlds, 'worlds,', sum((len(x['qs']) for x in out)), 'questions per model. Every answer re-derived from the text.')


def verify(data):
    # read the sentences back and place people without using the generator
    for x in data:
        g = defaultdict(list)
        for s in x['facts'].rstrip('.').split('. '):
            t = s.split()
            a, b = (t[0], t[2]) if t[1] == 'and' else (t[0], t[-1])
            g[a].append((b, -1))
            g[b].append((a, 1))
        assert len(g) == 2 * N

        def place(a):
            # links away, steps up the order
            Q = [(a, 0, 0)]
            seen = {a: (0, 0)}
            for n, d, p in Q:
                for m, s in g[n]:
                    if m not in seen:
                        seen[m] = (d + 1, p + s)
                        Q.append((m, *seen[m]))
            return seen
        for q in x['qs']:
            opts = q['q'].rstrip('?').split(': ')[1].split(' or ')
            assert set(opts) == {q['gold'], q['wrong']} and (opts[0] == q['gold']) == bool(q['first'])
            P = place(q['wrong'] if x['con'] == 'Strict order' else q['q'].split(':')[0].split()[-1])
            if x['con'] == 'Strict order':
                assert P[q['gold']] == (q['k'], q['k'])
            elif x['con'] == 'Equivalence':
                assert P[q['gold']][0] == q['k'] and q['wrong'] not in P
            else:
                assert f" {NUMBER[q['k']]} " in q['q'] and P[q['gold']] == (q['k'], q['k']) and (P[q['wrong']][1] - q['k'] in ((1,) if q['k'] == 1 else (1, -1)))


def run(name, worlds):
    path = f'{HERE}/answers-{name}.jsonl'
    done = set()
    if os.path.exists(path):
        done = {tuple(decode(l)['id']) for l in open(path)}
    ctx = [x for x in map(decode, open(HERE + '/questions.jsonl')) if x['w'] < worlds]
    out = open(path, 'a', buffering=1)
    t0 = time.time()
    bad = []

    def one(x):
        # Keep questions from one world together for prompt caching.
        for j, q in enumerate(x['qs']):
            i = (x['w'], x['con'], x['word'], j)
            if i in done:
                continue
            body = dict(model=MODELS[name], messages=[dict(role='user', content=f"{x['facts']}\n\n{q['q']} Reply with only the name.")], temperature=0, reasoning_effort='none', max_tokens=10, user=f"{x['w']}-{x['word']}", response_format=dict(type='grammar', grammar='root ::= "%s" | "%s"' % (q['gold'], q['wrong'])))
            req = urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + os.environ['FIREWORKS_API_KEY'], 'User-Agent': 'python'})
            for n in range(7):
                try:
                    r = json.load(urllib.request.urlopen(req, timeout=30))
                    u = r['usage']
                    a = r['choices'][0]['message']['content'].strip()
                    assert a in (q['gold'], q['wrong']), a
                    out.write(encode(dict(id=i, a=a, tok=u['prompt_tokens'], cached=(u.get('prompt_tokens_details') or {}).get('cached_tokens', 0), think=(u.get('completion_tokens_details') or {}).get('reasoning_tokens', 0))) + '\n')
                    break
                except Exception as e:
                    err = repr(e)[:120]
                    time.sleep(1.6 ** n + random.random())
            else:
                bad.append(err)
    with ThreadPoolExecutor(100) as p:
        list(p.map(one, ctx))
    print(name, 'finished in', round(time.time() - t0), 's, failed', len(bad), bad[:2])


def load():
    ctx = {(x['w'], x['con'], x['word']): x['qs'] for x in map(decode, open(HERE + '/questions.jsonl'))}
    rows = []
    for m in MODELS:
        p = f'{HERE}/answers-{m}.jsonl'
        if os.path.exists(p):
            for z in map(decode, open(p)):
                w, con, word, j = z['id']
                if con not in WORDS:
                    continue
                q = ctx[w, con, word][j]
                rows.append(dict(z, m=m, w=w, con=con, word=word, **q, ok=z['a'] == q['gold']))
    return rows


def score():
    import numpy as np
    rows = load()
    rng = np.random.default_rng(0)
    res = {}
    for m in MODELS:
        R = [r for r in rows if r['m'] == m]
        if not R:
            continue
        W = max((r['w'] for r in R)) + 1
        boot = rng.multinomial(W, np.full(W, 1 / W), size=4000) / W
        T = {}
        print(f"\n{m}: {len(R)} answers, {W} worlds, reasoning tokens {sum((r['think'] or 0 for r in R))}, input tokens {sum((r['tok'] for r in R))}, cached {sum((r['cached'] or 0 for r in R))}")
        for con in WORDS:
            for k in FACTS[con]:
                a = np.zeros((W, 3, 2))
                for r in R:
                    if r['con'] == con and r['k'] == k:
                        a[r['w'], list(WORDS[con]).index(r['word']), r['first']] = r['ok']
                T[con, k] = a.mean(2)
                x = T[con, k].mean(1)
                lo, hi = np.quantile(boot @ x, [0.025, 0.975])
                res[m, con, k] = (x.mean(), lo, hi, T[con, k].mean(0))
                print(f'  {con:17} {k} facts  {100 * x.mean():5.1f}  [{100 * lo:.0f}, {100 * hi:.0f}]  ' + '  '.join((f'{n} {100 * v:.0f}' for n, v in zip(WORDS[con], T[con, k].mean(0)))) + f'   picks first-named {100 * np.mean([a[:, :, 1].mean(), 1 - a[:, :, 0].mean()]):.0f}%')
        for a, b in (('Strict order', 'Equivalence'), ('Strict order', 'Successor'), ('Equivalence', 'Successor')):
            print(f'  {a} minus {b}: ' + ', '.join(('%d facts %+.0f [%.0f, %.0f]' % (k, 100 * d.mean(), *100 * np.quantile(boot @ d, [0.025, 0.975])) for k in FACTS[a] if (b, k) in T for d in [(T[a, k] - T[b, k]).mean(1)])))
        shared = FACTS['Strict order']
        pairs = ((0, 1), (0, 2), (1, 2))
        cons = list(WORDS)
        print('  average gap in points at', shared, 'facts: between constraints', [round(100 * np.mean([abs(res[m, cons[a], k][0] - res[m, cons[b], k][0]) for a, b in pairs]), 1) for k in shared], '| between wordings of one constraint', [round(100 * np.mean([abs(res[m, c, k][3][a] - res[m, c, k][3][b]) for c in cons for a, b in pairs]), 1) for k in shared])
    return res


def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    res = score()
    plt.rcParams.update({'font.family': ['Helvetica Neue', 'Arial', 'DejaVu Sans'], 'font.size': 12})
    ink, soft = ('#191919', '#666666')
    col = dict(zip(WORDS, ('#257de0', '#f47230', '#00b894')))
    mark = dict(zip(WORDS, 'osD'))
    ms = [m for m in MODELS if (m, 'Strict order', 1) in res]
    fig, ax = plt.subplots(1, len(ms), figsize=(5.0 * len(ms), 4.9), sharey=True, squeeze=False)
    for x, m in zip(ax[0], ms):
        x.axhline(50, color=soft, lw=1.5, dashes=(6, 4), zorder=1)
        x.text(0.05, 49, 'Chance, 50%', ha='left', va='top', color=soft, fontsize=10)
        for c in WORDS:
            k = FACTS[c]
            r = [res[m, c, i] for i in k]
            x.fill_between(k, [100 * v[1] for v in r], [100 * v[2] for v in r], color=col[c], alpha=0.13, lw=0, zorder=2)
            for j in range(3):
                x.plot((0, *k), [100] + [100 * v[3][j] for v in r], color=col[c], lw=0.9, alpha=0.5, zorder=3)
            x.plot((0, *k), [100] + [100 * v[0] for v in r], color=col[c], lw=2, marker=mark[c], markevery=slice(1, None), ms=8, mec='white', mew=1.5, solid_capstyle='round', label=c, zorder=4)
        x.set_title({'deepseek': 'DeepSeek V4.1 Flash', 'kimi': 'Kimi K3', 'hy4': 'HY4 Flash'}[m], loc='left', color=ink, fontsize=13, fontweight='bold')
        x.set_xlabel('Number of hops', color=soft)
        x.set_xlim(-0.1, 7.25)
        x.set_ylim(35, 103)
        x.set_xticks(range(8))
        x.grid(axis='y', color='#e6e6e6', lw=1)
        x.set_axisbelow(True)
        x.tick_params(colors=soft, length=0)
        [x.spines[n].set_visible(False) for n in ('top', 'right', 'left')]
        x.spines['bottom'].set_color('#cccccc')
    ax[0][0].set_ylabel('Correct answers (%)', color=soft)
    h, l = ax[0][0].get_legend_handles_labels()
    fig.legend(h, l, loc='upper left', bbox_to_anchor=(0.055, 0.93), ncol=3, frameon=False, labelcolor=ink, handlelength=2)
    fig.suptitle('In-context accuracy by constraint', x=0.062, y=0.985, ha='left', color=ink, fontsize=15, fontweight='bold')
    fig.text(0.062, 0.012, 'Thick lines show three-wording means with 95% intervals across worlds. Thin lines show individual wordings.', color=soft, fontsize=10)
    fig.tight_layout(rect=(0, 0.045, 1, 0.87))
    fig.savefig(RESULTS + '/accuracy.png', dpi=180)
    fig.savefig(RESULTS + '/accuracy.pdf')

# the three models averaged with equal weight, one line per constraint
def average():
    import numpy as np, matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rng = np.random.default_rng(0)
    tot = defaultdict(float)
    cnt = defaultdict(int)
    W = 400
    half = 200
    cons = list(WORDS)
    ks = FACTS['Strict order']
    ms = list(MODELS)
    A = np.full((len(ms), len(cons), len(ks), W), np.nan)
    for r in load():
        i = (ms.index(r['m']), cons.index(r['con']), ks.index(r['k']), r['w'])
        tot[i] += r['ok']
        cnt[i] += 1
    # 3 wordings x 2 name orders per world
    for i, n in cnt.items():
        assert n == 6
        A[i] = tot[i] / n
    # Resample shared worlds together. Kimi answered only the first 200.
    B = np.hstack([rng.multinomial(half, np.full(half, 1 / half), size=4000) for _ in range(2)])
    seen = [~np.isnan(A[m, 0, 0]) for m in range(len(ms))]
    assert [s.sum() for s in seen] == [400, 200, 400]
    mean = np.nanmean(A, 3)
    bs = np.stack([np.nan_to_num(A[m]) @ (B * seen[m]).T / (B * seen[m]).sum(1) for m in range(len(ms))]).mean(0)
    avg = mean.mean(0)
    lo, hi = np.quantile(bs, [0.025, 0.975], axis=2)
    print('Average of three models, equal weight')
    print('facts      ' + ''.join((f'{k:>14}' for k in ks)))
    for c, n in enumerate(cons):
        print(f'{n:17}' + ''.join((f'{100 * avg[c, j]:5.0f} [{100 * lo[c, j]:.0f}, {100 * hi[c, j]:.0f}]'.rjust(14) for j in range(len(ks)))))
    print(f"{'All three':11}" + ''.join((f'{100 * v:.0f}'.rjust(14) for v in avg.mean(0))))
    plt.rcParams.update({'font.family': ['Helvetica Neue', 'Arial', 'DejaVu Sans'], 'font.size': 12})
    ink, soft = ('#191919', '#666666')
    fig, x = plt.subplots(figsize=(7.2, 5.2))
    x.axhline(50, color=soft, lw=1.5, dashes=(6, 4), zorder=1)
    x.text(0.05, 49, 'Chance, 50%', ha='left', va='top', color=soft, fontsize=10)
    for c, (n, col, mk) in enumerate(zip(cons, ('#257de0', '#f47230', '#00b894'), 'osD')):
        x.fill_between(ks, 100 * lo[c], 100 * hi[c], color=col, alpha=0.15, lw=0, zorder=2)
        x.plot((0, *ks), [100, *(100 * avg[c])], color=col, lw=2, marker=mk, markevery=slice(1, None), ms=8, mec='white', mew=1.5, label=n, zorder=4)
    x.set_xlabel('Number of hops', color=soft)
    x.set_ylabel('Correct answers (%)', color=soft)
    x.set_xlim(-0.1, 7.25)
    x.set_ylim(35, 103)
    x.set_xticks(range(8))
    x.grid(axis='y', color='#e6e6e6', lw=1)
    x.set_axisbelow(True)
    x.tick_params(colors=soft, length=0)
    [x.spines[n].set_visible(False) for n in ('top', 'right', 'left')]
    x.spines['bottom'].set_color('#cccccc')
    x.legend(loc='upper right', frameon=False, labelcolor=ink)
    fig.suptitle('Accuracy by constraint, averaged across three models', x=0.03, y=0.975, ha='left', color=ink, fontsize=15, fontweight='bold')
    fig.text(0.03, 0.018, 'DeepSeek V4.1 Flash, Kimi K3 and HY4 Flash, equal weight, no reasoning. Bands: 95% interval over random worlds.', color=soft, fontsize=9)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    fig.savefig(RESULTS + '/accuracy-average.png', dpi=180)
    fig.savefig(RESULTS + '/accuracy-average.pdf')


if __name__ == '__main__':
    os.makedirs(HERE, exist_ok=True)
    os.makedirs(RESULTS, exist_ok=True)
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    c = sys.argv[1]
    if c == 'make':
        make(int(sys.argv[2]))
    elif c == 'run':
        run(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9)
    elif c == 'score':
        score()
    elif c == 'plot':
        plot()
    elif c == 'average':
        average()
