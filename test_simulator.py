import unittest
from simulator import parse,schedule
class SchedulingTests(unittest.TestCase):
    def check_case(self,spec,q,expected):
        for algo, expected_finishes in expected.items():
            gantt,rows,turn,wait,switch=schedule(parse(spec),algo,q)
            self.assertEqual([r[4] for r in rows],expected_finishes)
            self.assertEqual(sum(b-a for n,a,b in gantt if n!='IDLE'),sum(r[2] for r in rows))
            self.assertTrue(all(r[5]==r[4]-r[1] and r[6]==r[5]-r[2] for r in rows))
    def test_variant_4(self):
        self.check_case('A:4:0,B:6:1,C:2:2,D:7:4',2,{'FCFS':[4,10,12,19],'SJF':[4,12,6,19],'RR':[8,16,6,19]})
    def test_simultaneous(self):
        self.check_case('A:3:0,B:2:0,C:1:0',1,{'FCFS':[3,5,6],'SJF':[6,3,1],'RR':[6,5,3]})
    def test_idle(self):
        self.check_case('A:2:2,B:1:6',2,{'FCFS':[4,7],'SJF':[4,7],'RR':[4,7]})
    def test_invalid(self):
        for s in ('','A:-1:0','A:2:-1','A:1:0,A:2:0'):
            with self.assertRaises(ValueError):parse(s)
        with self.assertRaises(ValueError):schedule(parse('A:1:0'),'RR',0)
if __name__=='__main__':unittest.main(verbosity=2)
