import json
import unittest
from experiment import P, features, metrics, generate, evaluate

class TestTMAS(unittest.TestCase):
    def setUp(self):
        self.edges=[[0,1,2,40],[1,1,3,60],[2,2,4,40],[3,3,5,60],[4,4,6,40],[30,5,6,60]]

    def test_amount_not_tripled(self):
        self.assertEqual(features(self.edges)[:2], (100,30))
        d=evaluate([dict(edges=self.edges,truth=1)])
        self.assertEqual(metrics(d,'綜合'),[1,0,0,0,0])
        self.assertEqual(metrics(d,'金額'),[0,0,1,0,10000])
        self.assertEqual(metrics(d,'綜合',100,29)[2],1)

    def test_no_false_merge(self):
        for row,col,value in [(5,2,7),(5,3,59),(5,0,3),(3,2,4)]:
            e=[a[:] for a in self.edges]
            e[row][col]=value
            self.assertFalse(features(e)[2])

    def test_labels_hidden(self):
        d=evaluate([dict(edges=self.edges,truth=i) for i in [0,1]])
        self.assertEqual(metrics(d,'綜合'),[1,1,0,0,500])

    def test_reproduction(self):
        d=evaluate(generate(20261215))
        self.assertEqual(d,json.loads((P/'data.json').read_text(encoding='utf8')))
        r=json.loads((P/'results.json').read_text(encoding='utf8'))
        self.assertEqual(min(r['grid'],key=lambda g:g[-1])[:2],r['best'])
        self.assertEqual(metrics(d[500:],'綜合',*r['best']),[40,40,10,410,120000])
        self.assertEqual(sum(w['truth'] for w in d[500:]),50)
        self.assertEqual(len({a for w in d for e in w['edges'] for a in e[1:3]}),500)

if __name__=='__main__':
    unittest.main()
