"""Repeat the complete calibration/test procedure without changing the original run."""
from experiment import generate, evaluate, metrics, P
import json
from statistics import mean

def repeat(seed):
    data = evaluate(generate(seed))
    cal, test = data[:500], data[500:]
    grid = [(a, t) for a in (25,50,100,150,200) for t in (10,20,30,45,60)]
    best = min(grid, key=lambda g: metrics(cal, '綜合', *g)[-1])
    return dict(seed=seed, best=best, baseline=metrics(test,'金額'),
                structure=metrics(test,'結構'), default=metrics(test,'綜合'),
                selected=metrics(test,'綜合',*best))

if __name__ == '__main__':
    rows = [repeat(seed) for seed in range(1000,1100)]
    summary = {k:[mean(c) for c in zip(*(r[k] for r in rows))]
               for k in ('baseline','structure','default','selected')}
    summary['wins_vs_structure']=sum(r['selected'][-1]<r['structure'][-1] for r in rows)
    summary['wins_vs_default']=sum(r['selected'][-1]<r['default'][-1] for r in rows)
    print(summary)
    (P/'robustness.json').write_text(json.dumps(dict(summary=summary,runs=rows),indent=2),encoding='utf8')
