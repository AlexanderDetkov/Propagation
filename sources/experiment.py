"""Compare memory, supplied facts, and both together.
python3 experiment.py make | run MODEL [WORLDS] | score | plot"""
import json, os, random, re, sys, time, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from records import decode, encode, ORIGINAL

HERE = str(BASE / 'data')
RESULTS = str(BASE / 'results')

MODELS={'deepseek':'accounts/fireworks/models/deepseek-v4p1-flash-1214','kimi':'accounts/fireworks/models/kimi-k3','hy4':'accounts/fireworks/models/hy4-flash'}
TITLE={'deepseek':'DeepSeek V4.1 Flash','kimi':'Kimi K3','hy4':'HY4 Flash'}
COLORS=('#8a63d2','#c98a00','#c4286a');FACTS=(1,2,3,4,5,7);N=20;WORLDS=120;SOURCES=('Memory','Context','Both');NUMBER={1:'one',2:'two',3:'three',4:'four',5:'five',7:'seven'}
L=lambda s:s.split(';')

# Use two runs of 20 for ordered lists and 20 members per group.
PRES=[L("George Washington;John Adams;Thomas Jefferson;James Madison;James Monroe;John Quincy Adams;Andrew Jackson;Martin Van Buren;William Henry Harrison;John Tyler;James K. Polk;Zachary Taylor;Millard Fillmore;Franklin Pierce;James Buchanan;Abraham Lincoln;Andrew Johnson;Ulysses S. Grant;Rutherford B. Hayes;James A. Garfield"),
      L("William McKinley;Theodore Roosevelt;William Howard Taft;Woodrow Wilson;Warren G. Harding;Calvin Coolidge;Herbert Hoover;Franklin D. Roosevelt;Harry S. Truman;Dwight D. Eisenhower;John F. Kennedy;Lyndon B. Johnson;Richard Nixon;Gerald Ford;Jimmy Carter;Ronald Reagan;George H. W. Bush;Bill Clinton;George W. Bush;Barack Obama")]
ELEM=L("Hydrogen;Helium;Lithium;Beryllium;Boron;Carbon;Nitrogen;Oxygen;Fluorine;Neon;Sodium;Magnesium;Aluminum;Silicon;Phosphorus;Sulfur;Chlorine;Argon;Potassium;Calcium;Scandium;Titanium;Vanadium;Chromium;Manganese;Iron;Cobalt;Nickel;Copper;Zinc;Gallium;Germanium;Arsenic;Selenium;Bromine;Krypton;Rubidium;Strontium;Yttrium;Zirconium;Niobium;Molybdenum;Technetium;Ruthenium;Rhodium;Palladium;Silver;Cadmium;Indium;Tin;Antimony;Tellurium;Iodine;Xenon")
FILM=L("One Flew Over the Cuckoo's Nest;Rocky;Annie Hall;The Deer Hunter;Kramer vs. Kramer;Ordinary People;Chariots of Fire;Gandhi;Terms of Endearment;Amadeus;Out of Africa;Platoon;The Last Emperor;Rain Man;Driving Miss Daisy;Dances with Wolves;The Silence of the Lambs;Unforgiven;Schindler's List;Forrest Gump;Braveheart;The English Patient;Titanic;Shakespeare in Love;American Beauty;Gladiator;A Beautiful Mind;Chicago;The Return of the King;Million Dollar Baby;Crash;The Departed;No Country for Old Men;Slumdog Millionaire;The Hurt Locker;The King's Speech;The Artist;Argo;12 Years a Slave;Birdman;Spotlight;Moonlight;The Shape of Water;Green Book;Parasite;Nomadland;CODA;Everything Everywhere All at Once;Oppenheimer;Anora")
CITY=[L("Paris;Lyon;Marseille;Toulouse;Nice;Nantes;Bordeaux;Lille;Strasbourg;Rennes;Grenoble;Dijon;Reims;Toulon;Montpellier;Rouen;Nancy;Metz;Tours;Limoges"),L("Berlin;Munich;Hamburg;Cologne;Frankfurt;Stuttgart;Dresden;Leipzig;Bremen;Hanover;Nuremberg;Düsseldorf;Dortmund;Essen;Bonn;Mannheim;Heidelberg;Freiburg;Augsburg;Kiel"),L("Rome;Milan;Naples;Turin;Florence;Venice;Bologna;Genoa;Palermo;Verona;Bari;Catania;Padua;Trieste;Parma;Pisa;Siena;Modena;Perugia;Bergamo")]
LAND=[L("France;Spain;Portugal;Germany;Italy;Poland;Austria;Belgium;Iceland;Denmark;Norway;Sweden;Finland;Greece;Ireland;Hungary;Romania;Bulgaria;Croatia;Switzerland"),L("Nigeria;Kenya;Ghana;Egypt;Morocco;Algeria;Tunisia;Ethiopia;Uganda;Tanzania;Senegal;Mali;Angola;Zambia;Zimbabwe;Botswana;Namibia;Mozambique;Cameroon;South Africa"),L("Japan;China;India;Vietnam;Thailand;Nepal;Mongolia;Laos;Cambodia;Malaysia;Pakistan;Bangladesh;South Korea;Bhutan;Indonesia;Iran;Iraq;Saudi Arabia;Sri Lanka;Myanmar")]
SPORT=[L("Lionel Messi;Cristiano Ronaldo;Pelé;Diego Maradona;Zinedine Zidane;Neymar;Kylian Mbappé;David Beckham;Thierry Henry;Wayne Rooney;Andrés Iniesta;Xavi;Ronaldinho;Johan Cruyff;Franz Beckenbauer;Luka Modrić;Mohamed Salah;Robert Lewandowski;Karim Benzema;Harry Kane"),L("Michael Jordan;LeBron James;Kobe Bryant;Shaquille O'Neal;Stephen Curry;Kevin Durant;Larry Bird;Magic Johnson;Tim Duncan;Bill Russell;Wilt Chamberlain;Kareem Abdul-Jabbar;Allen Iverson;Dirk Nowitzki;James Harden;Russell Westbrook;Kevin Garnett;Scottie Pippen;Charles Barkley;Giannis Antetokounmpo"),L("Roger Federer;Rafael Nadal;Novak Djokovic;Andy Murray;Pete Sampras;Andre Agassi;John McEnroe;Björn Borg;Jimmy Connors;Boris Becker;Stefan Edberg;Ivan Lendl;Serena Williams;Venus Williams;Steffi Graf;Martina Navratilova;Chris Evert;Billie Jean King;Naomi Osaka;Carlos Alcaraz")]

# Invented things of the same kind, for the in-context condition.
STEM="Darv Velk Mort Tasc Kelb Norv Zand Lupr Gavr Hesk Jorb Pelt Quor Rask Sovr Tirn Ulm Wext Yarl Brond Crev Drosk Flink Grast Hulv Imbr Jask Klom Lorv Mend Nask Oxt Prand Rulk Stev Trosk Umbr Vand Wolk Zept".split()
FIRST="Adam Brian Carl Daniel Edward Frank Gary Henry Ivan Jacob Kevin Leo Martin Nathan Oscar Peter Quentin Robert Simon Thomas Victor Walter Albert Bruce Colin Dennis Eric Felix Gordon Harold Isaac Joel Keith Louis Marcus Neil Owen Philip Ralph Stuart".split()
LAST="Ashby Barlow Corwin Dunmore Ellery Fenwick Garrick Halloway Ingram Jessup Kirkwood Langley Merrow Norwood Oakes Pembroke Quill Redfern Sandler Thornby Underhill Vickers Wexford Yardley Ainsley Birch Coldwell Drayton Eastman Farrow Greaves Hobson Ives Kendrick Lockwood Mossman Nettles Orwin Prescott Rushton".split()
ADJ="Silver Quiet Broken Hidden Golden Distant Burning Frozen Crimson Hollow Winter Paper Velvet Iron Lonely Secret Amber Gentle Savage Final".split();NOUN="Harbor Lantern Orchard River Garden Station Meadow Mirror Bridge Valley".split()

def invent(kind, r):
    if kind == 'person':
        a, b = (r.sample(FIRST, 40), r.sample(LAST, 40))
        return [f'{x} {y}' for x, y in zip(a, b)]
    if kind == 'film':
        return [f'The {a} {b}' for a, b in r.sample([(a, b) for a in ADJ for b in NOUN], 40)]
    return [s + r.choice(dict(element=['ium'], city=['ford', 'en', 'burg', 'ville'], land=['ia', 'land', 'ova', 'istan'])[kind]) for s in r.sample(STEM, 40)]

# (kind of thing, fact, question)
SETS = {'Equivalence': {'cities': ('city', '{} and {} are in the same country.', 'Which city is in the same country as {}: {} or {}?'), 'countries': ('land', '{} and {} are on the same continent.', 'Which country is on the same continent as {}: {} or {}?'), 'athletes': ('person', '{} and {} play the same sport.', 'Who plays the same sport as {}: {} or {}?')}, 'Strict order': {'presidents': ('person', '{} was president before {}.', 'Who was president first: {} or {}?'), 'elements': ('element', '{} comes before {} in the periodic table.', 'Which element comes first in the periodic table: {} or {}?'), 'films': ('film', '{} won Best Picture before {}.', 'Which film won Best Picture first: {} or {}?')}, 'Successor': {'presidents': ('person', '{} came one place after {} in the list of presidents.', 'Who came {} place{} after {} in the list of presidents: {} or {}?'), 'elements': ('element', '{} comes one place after {} in the periodic table.', 'Which element comes {} place{} after {} in the periodic table: {} or {}?'), 'films': ('film', '{} won Best Picture one year after {}.', 'Which film won Best Picture {} year{} after {}: {} or {}?')}}

def chains(name, r):
    if name == 'presidents':
        c = [*PRES]
    elif name in ('elements', 'films'):
        a = ELEM if name == 'elements' else FILM
        s = sorted(r.sample(range(len(a) - 2 * N + 1), 2))
        c = [a[s[0]:s[0] + N], a[s[1] + N:s[1] + 2 * N]]
    else:
        c = [r.sample(g, N) for g in r.sample(dict(cities=CITY, countries=LAND, athletes=SPORT)[name], 2)]
    r.shuffle(c)
    return c


def make():
    with open(f'{HERE}/questions.jsonl', 'w') as out:
        for w in range(WORLDS):
            for con, sets in SETS.items():
                for name, (kind, fact, question) in sets.items():
                    r = random.Random(f'{w} {ORIGINAL[con]} {name}')
                    C = chains(name, r)
                    new = dict(zip(C[0] + C[1], invent(kind, r)))
                    links = [(c[i], c[i + 1], r.random() < 0.5) for c in C for i in range(N - 1)]
                    r.shuffle(links)
                    qs = []
                    # Keep the targets at least two links from the ends.
                    for n, k in enumerate(FACTS):
                        A, B = r.sample(C, 2)
                        i = r.randrange(2, N - 3 - k)
                        off = 1 if k == 1 or (w + n) % 2 else -1
                        who, g, b = {'Equivalence': ((A[i],), A[i + k], B[i + k]), 'Strict order': ((), A[i], A[i + k]), 'Successor': ((A[i],), A[i + k], A[i + k + off])}[con]
                        qs.append(dict(k=k, who=who, gold=g, wrong=b, first=w // 2 % 2))
                    for src in SOURCES:
                        f = (lambda x: new[x]) if src == 'Context' else lambda x: x
                        text = []
                        for x, y, flip in links:
                            text.append(fact.format(*map(f, (x, y) if con == 'Strict order' or (con == 'Equivalence' and (not flip)) else (y, x))))
                        Q = []
                        for q in qs:
                            o = (q['gold'], q['wrong']) if q['first'] else (q['wrong'], q['gold'])
                            num = (NUMBER[q['k']], 's' * (q['k'] > 1)) if con == 'Successor' else ()
                            Q.append(dict(k=q['k'], q=question.format(*num, *map(f, (*q['who'], *o))), gold=f(q['gold']), wrong=f(q['wrong']), pair='|'.join((*q['who'], q['gold'], q['wrong']))))
                        out.write(encode(dict(w=w, con=con, set=name, src=src, facts='' if src == 'Memory' else ' '.join(text), qs=Q), ensure_ascii=False) + '\n')
    check()


def check():
    """Check the supplied facts and match memory questions to their paired references."""
    n = 0
    real = {}
    names = '|'.join(map(re.escape, sorted({z for c in (*PRES, ELEM, FILM, *CITY, *LAND, *SPORT) for z in c}, key=len, reverse=True)))
    for x in map(decode, open(f'{HERE}/questions.jsonl')):
        _, fact, question = SETS[x['con']][x['set']]
        rx = re.compile(re.escape(fact).replace('\\{\\}', '(' + names + ')' if x['src'] == 'Both' else '([^.]+?)'))
        qx = re.compile(re.escape(question).replace('\\{\\}', '(.*?)') + '$')
        if x['src'] == 'Both':
            assert [(q['q'], q['gold']) for q in x['qs']] == real[x['w'], x['con'], x['set']]
        if x['src'] == 'Memory':
            real[x['w'], x['con'], x['set']] = [(q['q'], q['gold']) for q in x['qs']]
            n += len(x['qs'])
            continue
        g = defaultdict(list)
        S = [tuple((z.strip() for z in s)) for s in rx.findall(x['facts'])]
        assert len(S) == 2 * N - 2 and ' '.join((fact.format(*s) for s in S)) == x['facts']
        for a, b in S:
            if x['con'] == 'Successor':
                a, b = (b, a)
            g[a].append((b, 1))
            g[b].append((a, -1))
        assert len(g) == 2 * N
        for q in x['qs']:
            p = qx.match(q['q']).groups()
            opts = p[-2:]
            start = q['gold'] if x['con'] == 'Strict order' else p[-3]
            D = {start: (0, 0)}
            todo = [start]
            for z in todo:
                for m, s in g[z]:
                    if m not in D:
                        D[m] = (D[z][0] + 1, D[z][1] + s)
                        todo.append(m)
            assert set(opts) == {q['gold'], q['wrong']} and len(set(opts)) == 2
            if x['con'] == 'Equivalence':
                assert D[q['gold']][0] == q['k'] and q['wrong'] not in D
            elif x['con'] == 'Strict order':
                assert D[q['wrong']] == (q['k'], q['k'])
            else:
                assert p[0] == NUMBER[q['k']] and D[q['gold']] == (q['k'], q['k']) and (abs(D[q['wrong']][1] - q['k']) == 1)
            n += 1
    print(n, 'questions checked against reference pairs or supplied facts')


def run(name, worlds):
    path = f'{HERE}/answers-{name}.jsonl'
    done = {tuple(decode(l)['id']) for l in open(path)} if os.path.exists(path) else set()
    J = []
    for x in map(decode, open(f'{HERE}/questions.jsonl')):
        if x['w'] < worlds:
            for q in x['qs']:
                i = (x['w'], x['con'], x['set'], x['src'], q['k'])
                if i not in done:
                    J.append((i, (x['facts'] + '\n\n' if x['facts'] else '') + q['q'] + ' Reply with only the name.', q))

    def ask(j):
        i, prompt, q = j
        b = dict(model=MODELS[name], messages=[dict(role='user', content=prompt)], temperature=0, reasoning_effort='none', max_tokens=30, response_format=dict(type='grammar', grammar='root ::= ' + ' | '.join((json.dumps(o, ensure_ascii=False) for o in sorted((q['gold'], q['wrong']))))))
        for n in range(7):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions', data=json.dumps(b).encode(), headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + os.environ['FIREWORKS_API_KEY'], 'User-Agent': 'python'}), timeout=30))
                u = r['usage']
                a = r['choices'][0]['message']['content'].strip()
                if a in (q['gold'], q['wrong']):
                    return dict(id=i, pair=q['pair'], a=a, ok=a == q['gold'], first=q['q'].split(': ')[-1].startswith(a + ' or '), tok=u['prompt_tokens'], think=(u.get('completion_tokens_details') or {}).get('reasoning_tokens') or 0)
            except Exception:
                pass
            time.sleep(1.5 ** n)
    t = time.time()
    bad = 0
    with ThreadPoolExecutor(110) as p, open(path, 'a') as out:
        for f in as_completed([p.submit(ask, j) for j in J]):
            if f.result():
                out.write(encode(f.result(), ensure_ascii=False) + '\n')
            else:
                bad += 1
    print(f'{name}: {len(J)} asked, {bad} failed, {time.time() - t:.0f} s')


def load():
    import numpy as np
    A = {}
    for m in MODELS:
        p = f'{HERE}/answers-{m}.jsonl'
        if os.path.exists(p):
            A[m] = [decode(l) for l in open(p)]
    # resample distinct real question pairs

    def stat(rows, B=2000):
        g = defaultdict(list)
        for x in rows:
            g[x['id'][2], x['pair']].append(x['ok'])
        s = np.array([(sum(v), len(v)) for v in g.values()], float)
        i = np.random.default_rng(0).integers(0, len(s), (B, len(s)))
        b = s[i].sum(1)
        b = b[:, 0] / b[:, 1]
        return (100 * s[:, 0].sum() / s[:, 1].sum(), *100 * np.quantile(b, (0.025, 0.975)))
    return (A, stat)

# source a minus source b on the same questions
def gap(R, con, k, a, b, B=2000):
    import numpy as np
    g = defaultdict(lambda: [0, 0])
    for x in R:
        w, c, s, src, kk = x['id']
        if (c, kk) == (con, k) and src in (a, b):
            v = g[s, x['pair']]
            v[0] += x['ok'] * (1 if src == a else -1)
            v[1] += 0.5
    v = np.array(list(g.values()), float)
    i = np.random.default_rng(0).integers(0, len(v), (B, len(v)))
    t = v[i].sum(1)
    t = 100 * t[:, 0] / t[:, 1]
    return (100 * v[:, 0].sum() / v[:, 1].sum(), *np.quantile(t, (0.025, 0.975)))


def score():
    A, stat = load()
    for m, R in A.items():
        print(f"\n{TITLE[m]}: {len(R)} answers, reasoning tokens {sum((x['think'] for x in R))}, input tokens {sum((x['tok'] for x in R))}")
        for con in SETS:
            for src in SOURCES:
                print(f'  {con:17} {src:11}', ' '.join(('%d: %3.0f [%.0f,%.0f] ' % (k, *stat([x for x in R if x['id'][1] == con and x['id'][3] == src and (x['id'][4] == k)])) for k in FACTS)))
        for con in SETS:
            for b in SOURCES[:2]:
                print(f'  {con:17} Both minus {b:11}', ' '.join(('%d: %+3.0f [%+.0f,%+.0f] ' % (k, *gap(R, con, k, 'Both', b)) for k in FACTS)))
        for con in SETS:
            for s in SETS[con]:
                print(f'    {con:17} {s:10}', ' | '.join((src + ' ' + ' '.join(('%3.0f' % (100 * sum(v) / len(v)) for k in FACTS for v in [[x['ok'] for x in R if tuple(x['id'][1:]) == (con, s, src, k)]])) for src in SOURCES)))


def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': ['Helvetica Neue', 'Arial', 'DejaVu Sans'], 'font.size': 12, 'pdf.fonttype': 42})
    A, stat = load()
    C = dict(zip(SOURCES, COLORS))
    mk = dict(zip(SOURCES, 'os^'))
    fig, ax = plt.subplots(len(A), 3, figsize=(12.5, 3.3 * len(A) + 1.5), sharex=True, sharey=True, squeeze=False)
    for i, (m, R) in enumerate(A.items()):
        for j, con in enumerate(SETS):
            a = ax[i, j]
            a.axhline(50, color='#666', lw=1.3, ls=(0, (5, 3)), zorder=1)
            for src in SOURCES:
                y = [stat([x for x in R if x['id'][1] == con and x['id'][3] == src and (x['id'][4] == k)]) for k in FACTS]
                a.fill_between(FACTS, [v[1] for v in y], [v[2] for v in y], color=C[src], alpha=0.13, lw=0)
                a.plot(FACTS, [v[0] for v in y], color=C[src], lw=2.2, marker=mk[src], ms=8, mec='white', mew=1.4, label=src, zorder=3, clip_on=False)
            a.set_ylim(35, 102)
            a.set_xticks(range(1, 8))
            a.set_yticks(range(40, 101, 20))
            a.grid(axis='y', color='#e6e6e6')
            a.set_axisbelow(True)
            a.tick_params(length=0, colors='#555')
            for z in ('top', 'right', 'left'):
                a.spines[z].set_visible(False)
            a.spines['bottom'].set_color('#bbb')
            if i == 0:
                a.set_title(con, loc='left', weight='bold', fontsize=14, pad=12)
            if j == 0:
                a.set_ylabel(TITLE[m] + '\nCorrect answers (%)', color='#333')
            if i == len(A) - 1:
                a.set_xlabel('Reference path length (facts)', color='#555')
    ax[0, 0].text(1, 51, 'Chance', fontsize=10, color='#555', va='bottom')
    fig.tight_layout(rect=(0, 0.03, 1, 1 - 1.05 / fig.get_figheight()))
    h = 1 - 0.12 / fig.get_figheight()
    x0 = ax[0, 0].get_position().x0
    fig.text(x0, h, 'Accuracy by constraint and source of evidence', fontsize=16, weight='bold', va='top')
    fig.legend(*ax[0, 0].get_legend_handles_labels(), loc='upper left', bbox_to_anchor=(x0 - 0.008, 1 - 0.45 / fig.get_figheight()), ncol=3, frameon=False, fontsize=12.5)
    fig.text(x0, 0.008, 'No reasoning. Average of three kinds of real facts per constraint. Shading: 95% interval over question pairs.', fontsize=10.5, color='#555')
    for e in ('png', 'pdf'):
        fig.savefig(f'{RESULTS}/accuracy.{e}', dpi=200)


if __name__ == '__main__':
    os.makedirs(HERE, exist_ok=True)
    os.makedirs(RESULTS, exist_ok=True)
    a = sys.argv[1:]
    actions = dict(make=make, check=check, score=score, plot=plot)
    if a and a[0] in actions:
        actions[a[0]]()
    elif a and a[0] == 'run':
        run(a[1], int(a[2]) if len(a) > 2 else WORLDS)
    else:
        raise SystemExit(__doc__)
