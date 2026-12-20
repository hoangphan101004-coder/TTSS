"""Dataset identity, independent integer reference and evidence validation."""
import hashlib
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
import numpy as np

METRICS = ('total_ms','allocation_ms','h2d_ms','kernel_ms','d2h_ms','final_ms')
FIELDS = ['n','repeat','order','backend','p','actual','L','G','W','dataset','result',
          'expected','abs_error',*METRICS]

def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False), 'utf-8')

def dataset(n, seed):
    rng = np.random.default_rng(seed+n)
    x,y = (rng.integers(-16,17,n,dtype=np.int16) for _ in range(2))
    # Products fit int16, and even the largest permitted sum fits int64.
    ref = int(np.sum(x*y, dtype=np.int64))/256
    a,b = x.astype(np.float32)/16, y.astype(np.float32)/16
    h = hashlib.sha256(a)
    h.update(b)
    return a,b,dict(sha256=h.hexdigest(), expected=ref, seed=seed+n)

def stats(values):
    q1,mid,q3 = np.percentile(values,[25,50,75])
    return dict(median=float(mid),min=min(values),max=max(values),q1=float(q1),
                q3=float(q3),iqr=float(q3-q1))

def summarize(rows, meta, manifest):
    jobs = {tuple(j) for j in meta['jobs']}
    if len(jobs)!=len(meta['jobs']) or len(set(meta['sizes']))!=len(meta['sizes']):
        raise ValueError('duplicate configuration')
    required = {(n,*j) for n in meta['sizes'] for j in jobs}
    groups = defaultdict(list)
    seen, orders = set(), set()
    for r in rows:
        n,p,t,l,g,w,i,k = (int(r[x]) for x in ('n','p','actual','L','G','W','repeat','order'))
        key = (n,r['backend'],p,l,g)
        if key not in required or w != l*g or p != t:
            raise ValueError('resource mismatch')
        if not (1<=i<=meta['repeats'] and 1<=k<=len(jobs)) or (key,i) in seen or (n,i,k) in orders:
            raise ValueError('invalid or duplicate trial')
        seen.add((key,i))
        orders.add((n,i,k))
        ref = manifest[str(n)]
        value,expected,err = map(float,(r['result'],r['expected'],r['abs_error']))
        if (r['dataset']!=ref['sha256'] or not math.isfinite(value) or
            expected!=ref['expected'] or value!=expected or err!=abs(value-expected)):
            raise ValueError('dataset or result mismatch')
        for field in METRICS if l else METRICS[:1]:
            v = float(r[field])
            if not math.isfinite(v) or v<0 or field=='total_ms' and v==0:
                raise ValueError('invalid measurement')
        groups[key].append(r)
    if set(groups)!=required or len(seen)!=len(required)*meta['repeats']:
        raise ValueError('incomplete experiment')
    result = {}
    for key,batch in sorted(groups.items()):
        n,name,p,l,g = key
        row = dict(n=n,backend=name,p=p,L=l,G=g,repeats=len(batch))
        for field in METRICS if l else METRICS[:1]:
            row[field] = stats([float(r[field]) for r in batch])
        result[key] = row
    for (n,name,p,l,g),r in result.items():
        def time(backend,threads=1):
            return result[n,backend,threads,0,0]['total_ms']['median']
        total = r['total_ms']['median']
        if ('serial',1,0,0) in jobs:
            r['S_serial'] = time('serial')/total
        r['S_numpy'] = time('numpy')/total if ('numpy',1,0,0) in jobs else None
        if name=='threads':
            r['S'] = time('threads')/total
            r['E'] = r['S']/p
        if l and ('threads',1,0,0) in jobs:
            r['S_best_cpu'] = min(time('threads',q) for b,q,_,_ in jobs if b=='threads')/total
    return list(result.values())

def analyze(folder):
    def read(name):
        return json.loads((folder/name).read_text('utf-8'))
    meta = read('environment.json')
    if meta['status']!='complete':
        raise ValueError('unfinished run')
    manifest = read('dataset_manifest.json')
    for n in meta['sizes']:
        if dataset(n,meta['seed'])[2]!=manifest[str(n)]:
            raise ValueError('reconstructed data differs from manifest')
    with (folder/'raw.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    summary = summarize(rows,meta,manifest)
    save(folder/'summary.json',summary)
    flat = []
    for r in summary:
        record = {k:v for k,v in r.items() if k not in METRICS}
        for metric in METRICS:
            record.update({metric+'_'+k:v for k,v in r.get(metric,{}).items()})
        flat.append(record)
    with (folder/'summary.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,list(dict.fromkeys(k for r in flat for k in r)))
        writer.writeheader()
        writer.writerows(flat)
    return meta,summary,rows

