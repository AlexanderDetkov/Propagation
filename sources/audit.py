"""Check completeness, answers and overlap in the source comparison."""
import csv,sys
from pathlib import Path
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from records import decode

root=Path(sys.argv[1]) if len(sys.argv)>1 else (BASE / 'data')
dest=Path(sys.argv[2]) if len(sys.argv)>2 else (BASE / 'results')
dest.mkdir(parents=True, exist_ok=True)
q = {}
for r in map(decode, (root / 'questions.jsonl').open()):
    for a in r['qs']:
        index = (r['w'], r['con'], r['set'], r['src'], a['k'])
        assert index not in q
        q[index] = (r['facts'], a)
rows = []
by_length = []
for model, n in [('deepseek', 120), ('kimi', 60), ('hy4', 120)]:
    results = list(map(decode, (root / f'answers-{model}.jsonl').open()))
    gold = {i for i in q if i[0] < n}
    assert len(results) == len(gold) and {tuple(x['id']) for x in results} == gold
    for x in results:
        i = tuple(x['id'])
        _, question = q[i]
        assert x['pair'] == question['pair'] and x['a'] in [question['gold'], question['wrong']]
        assert x['ok'] == (x['a'] == question['gold'])
        if i[3] == 'Memory':
            assert question == q[*i[:3], 'Both', i[4]][1]
    for c in ['Strict order', 'Equivalence', 'Successor']:
        for source in ['Memory', 'Both', 'Context']:
            b = [x for x in results if x['id'][1] == c and x['id'][3] == source]
            prompts = [(q[tuple(x['id'])][0], q[tuple(x['id'])][1]['q']) for x in b]
            rows.append(dict(model=model, task=c, source=source, answers=len(b), distinct_prompts=len(set(prompts)), accuracy=100 * sum((x['ok'] for x in b)) / len(b)))
            for k in sorted({x['id'][4] for x in b}):
                subset = [x for x in b if x['id'][4] == k]
                correct = sum((x['ok'] for x in subset))
                by_length.append(dict(model=model, constraint=c, source=source, k=k, answers=len(subset), correct=correct, accuracy=100 * correct / len(subset)))
    print('PASS', model, len(results), 'source responses')
with (dest / 'sources.csv').open('w', newline='') as f:
    out = csv.DictWriter(f, fieldnames=list(rows[0]))
    out.writeheader()
    out.writerows(rows)
with (dest / 'accuracy.csv').open('w', newline='') as stream:
    out = csv.DictWriter(stream, fieldnames=by_length[0])
    out.writeheader()
    out.writerows(by_length)
