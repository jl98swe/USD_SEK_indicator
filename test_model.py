import unittest
from model import *
from unittest.mock import patch
from update import fetch
import io


class TestModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w=weekly()

    def test_calendar(self):
        self.assertGreater(len(self.w),250)
        for a,b in zip(self.w,self.w[1:]):
            self.assertEqual((date.fromisoformat(b['date'])-date.fromisoformat(a['date'])).days,7)
            self.assertLessEqual(a['obs'],a['date'])
            self.assertAlmostEqual(a['eur']/a['euro'],a['fx'])

    def test_prefix(self):
        for c in CONFIG:
            a=analyse(self.w,c)
            for k in range(90,len(self.w),11):
                self.assertEqual(measure(self.w[:k],k,c),a['stream'][k-c[1]-c[2]-1])
            for k in (150,225):
                prior=analyse(self.w[:k],c)
                for x,y in zip(prior['stats'],a['stats']):
                    self.assertEqual(x['alerts'],[v for v in y['alerts'] if v[0]<=k])

    def test_score(self):
        for c in CONFIG:
            a=analyse(self.w,c)
            for r in a['stats']:
                self.assertLessEqual(len(r['matches']),r['n'])
                self.assertEqual(len({k for i,k,s in r['matches']}),len(r['matches']))
                for i,k,s in r['matches']:
                    self.assertTrue(i<k<=i+c[3])
                    self.assertIn((k,s),a['events'])
                    self.assertLess(i+c[3]+c[4],len(self.w))

    def test_synthetic_feeds(self):
        today=date.today().isoformat()
        with patch('update.urlopen',return_value=io.BytesIO(('observation_date,DGS2\n2021-01-04,0.11\n'+today+',4.1').encode())):
            self.assertEqual(fetch('DGS2')[today],4.1)
        with patch('update.urlopen',return_value=io.BytesIO(('[{"date":"2021-01-04","value":-0.1},{"date":"'+today+'","value":2.4}]').encode())):
            self.assertEqual(fetch('SEGVB2YC')[today],2.4)
