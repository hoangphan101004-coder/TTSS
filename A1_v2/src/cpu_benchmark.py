"""Standalone Windows CPU measurements. No OpenCL device required."""
import argparse
import csv
import hashlib
import json
import os
import platform
import random
import sys
from datetime import datetime
from pathlib import Path
from time import perf_counter

import numpy as np
from .native_cpu import CPU
from .evidence import FIELDS, analyze, dataset, save


def check(threads):
    for n in sorted({0, 1, 2, 3, 127, 4097, *(x for p in threads for x in (p-1,p,p+1))}):
        a,b,d = dataset(n,20227051)
        cpu=CPU(a,b,threads)
        try:
            for name,p in [('serial',1)]+[('threads',p) for p in threads]:
                v,t,_=cpu.run(name,p)
                if v!=d['expected'] or t!=p:
                    raise ValueError((n,name,p,t,v,d['expected']))
        finally:
            cpu.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--threads',nargs='+',type=int,required=True)
    parser.add_argument('--sizes',nargs='+',type=int,default=[10000,1000000,16000000])
    parser.add_argument('--repeats',type=int,default=15)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    ps=args.threads
    ns=args.sizes
    if len(ps)<2 or 1 not in ps or len(set(ps))!=len(ps) or min(ps)<1 or max(ps)>(os.cpu_count() or 1):
        parser.error('Select distinct supported thread counts including 1 and at least one other count')
    if len(ns)<3 or len(set(ns))!=len(ns) or min(ns)<1 or max(ns)>2**32-1 or args.repeats<5:
        parser.error('Require three distinct positive sizes and five or more repeats')
    out=args.output
    if out.exists():
        parser.error('Choose a fresh output directory')
    if not Path('dot.dll').is_file() or not Path('build-info.txt').is_file():
        parser.error('Build first from A1_v2 with scripts/build.ps1')
    check(ps)
    print('Native boundary checks passed')
    jobs=[('serial',1,0,0)]+[('threads',p,0,0) for p in ps]
    meta=dict(status='started',measured_at=datetime.now().astimezone().isoformat(),
              cpu=platform.processor(),logical=os.cpu_count(),os=platform.platform(),
              python=sys.version,numpy=np.__version__,seed=20227051,jobs=jobs,
              sizes=ns,repeats=args.repeats,warmups=2,generation_ms={},load_ms={},
              compiler=Path('build-info.txt').read_text('utf-8-sig').strip(),
              timing='CPU DLL call including ctypes and OpenMP team, RAM to scalar, ms')
    out.mkdir(parents=True)
    save(out/'environment.json',meta)
    save(out/'source_manifest.json',{p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
         for pat in ['native/*.cpp','src/*.py','scripts/build.ps1','dot.dll','build-info.txt']
         for p in Path('.').glob(pat)})
    rng=random.Random(meta['seed'])
    manifest={}
    with (out/'raw.csv').open('x',newline='') as f:
        writer=csv.DictWriter(f,FIELDS)
        writer.writeheader()
        for n in ns:
            start=perf_counter()
            a,b,d=dataset(n,meta['seed'])
            meta['generation_ms'][str(n)]=(perf_counter()-start)*1000
            manifest[str(n)]=d
            save(out/'dataset_manifest.json',manifest)
            start=perf_counter()
            cpu=CPU(a,b,ps)
            meta['load_ms'][str(n)]=(perf_counter()-start)*1000
            try:
                for i in range(-1,args.repeats+1):
                    batch=jobs.copy()
                    rng.shuffle(batch)
                    for k,(name,p,_,_) in enumerate(batch,1):
                        v,t,ms=cpu.run(name,p)
                        if t!=p or v!=d['expected'] or ms<=0:
                            raise ValueError((n,i,name,p,t,v,d['expected'],ms))
                        if i>0:
                            writer.writerow(dict(n=n,repeat=i,order=k,backend=name,p=p,actual=t,
                                L=0,G=0,W=0,dataset=d['sha256'],result=v,expected=d['expected'],
                                abs_error=abs(v-d['expected']),total_ms=ms))
                    f.flush()
            finally:
                cpu.close()
            print(n,'verified')
    meta['status']='complete'
    save(out/'environment.json',meta)
    _,summary,rows=analyze(out)
    print('Verified',len(rows),'rows and',len(summary),'configurations')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for n in ns:
        batch=[r for r in summary if r['n']==n and r['backend']=='threads']
        for ax,key in zip(axes,['S','E']):
            ax.plot([r['p'] for r in batch],[r[key] for r in batch],marker='o',label=f'N={n:,}')
    for ax,title in zip(axes,['Speedup S(p)','Hiệu suất E(p)']):
        ax.set(xlabel='Số luồng thực tế',ylabel=title,xticks=sorted(ps))
        ax.grid(alpha=.25)
        ax.legend()
    fig.savefig(out/'cpu_scaling.png',dpi=160)
    plt.close(fig)


if __name__=='__main__':
    main()
