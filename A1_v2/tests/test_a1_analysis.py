import unittest
from src.evidence import stats,summarize,dataset,METRICS

class Evidence(unittest.TestCase):
    def setUp(self):
        jobs = [('serial',1,0,0),('threads',1,0,0),('threads',2,0,0),('gpu',0,128,32)]
        self.meta = dict(sizes=[10],jobs=jobs,repeats=5)
        d = dataset(10,42)[2]
        self.manifest = {'10':d}
        self.rows = []
        for i in range(1,6):
            for k,(b,p,l,g) in enumerate(jobs,1):
                r = dict.fromkeys(METRICS,0)
                r.update(n=10,repeat=i,order=k,backend=b,p=p,actual=p,L=l,G=g,W=l*g,
                         dataset=d['sha256'],result=d['expected'],expected=d['expected'],
                         abs_error=0,total_ms=[10,12,8,4][k-1])
                self.rows.append(r)

    def test_stats(self):
        self.assertEqual(stats([100,1,4,3,2])['iqr'],2)
        s = summarize(self.rows,self.meta,self.manifest)
        self.assertEqual(next(r['E'] for r in s if r['p']==2),.75)
        self.assertEqual(next(r['S_best_cpu'] for r in s if r['L']),2)

    def test_reject(self):
        for patch in [dict(W=999),dict(expected=999,result=999),dict(actual=3),
                      dict(total_ms=float('inf')),dict(dataset='wrong'),dict(order=1),
                      dict(abs_error=1),dict(kernel_ms=-1)]:
            with self.subTest(change=patch), self.assertRaises(ValueError):
                summarize(self.rows[:-1]+[self.rows[-1]|patch],self.meta,self.manifest)
        for rows in [self.rows[:-1],self.rows+self.rows[:1]]:
            with self.assertRaises(ValueError):
                summarize(rows,self.meta,self.manifest)
