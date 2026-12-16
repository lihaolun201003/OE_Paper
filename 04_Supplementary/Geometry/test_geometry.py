"""Small synthetic regression tests. No research run or original source tree is needed."""
import sys, math, unittest
from itertools import combinations
sys.dont_write_bytecode=True
from certificate_audit import independent_count, alternating
from curve_metrics import Segment, intersections, ramp_tangents

def line(i,a,b):
    return Segment(i,dict(kind='line',p0=a,p1=b))

def upper(i,x,y):
    return Segment(i,dict(kind='arc',center=(x,y),p0=(x+15,y),p1=(x-15,y),radius=15,sweep=math.pi))

def hits(*primitives):
    return list(intersections({25:list(primitives)}))

def pairings(points):
    if not points:
        yield []
        return
    for j in range(1,len(points)):
        for sub in pairings(points[1:j]+points[j+1:]):
            yield [(points[0],points[j]),*sub]

class Recount(unittest.TestCase):
    def test_deduplicate_join(self):
        events=hits(line(1,(0,20),(15,20)),line(1,(15,20),(30,20)),line(2,(15,0),(15,40)))
        self.assertEqual(events,[(25,1,2,15.,20.,90.)])
    def test_projected_overlap(self):
        separated={25:[line(1,(0,20),(30,20))],75:[line(2,(15,0),(15,40))]}
        self.assertEqual(list(intersections(separated)),[])
    def test_multiple_events_one_pair(self):
        a,b=hits(line(2,(0,30),(50,30)),upper(1,25,25))
        self.assertEqual(a[:3],b[:3])
        self.assertAlmostEqual(abs(a[3]-b[3]),2*math.sqrt(200))
        self.assertAlmostEqual(a[-1],math.degrees(math.acos(1/3)))
    def test_two_arcs(self):
        e,=hits(upper(1,30,30),upper(2,40,30))
        self.assertAlmostEqual(e[3],35.)
        self.assertAlmostEqual(e[4],30+math.sqrt(200))
    def test_reject_tangent(self):
        with self.assertRaisesRegex(ValueError,'tangent contact'):
            hits(line(2,(0,40),(50,40)),upper(1,25,25))
    def test_3d_rotation(self):
        theta=.1
        q=dict(kind='inclined_arc',start=(10,20,0),center=(10,20,15),radius_mm=15,sweep_rad=theta,
               end=(10+15*math.sin(theta),20,15*(1-math.cos(theta))))
        t=ramp_tangents(q,(1,0,0),7,.1)
        self.assertLess(math.dist(t,(math.cos(theta),0,math.sin(theta))),1e-10)
        with self.assertRaisesRegex(ValueError,'slope reversal'):
            ramp_tangents(q,(1,0,0),7,-.1)
    def test_interval_recurrence_against_exhaustion(self):
        checked=0
        for n in range(1,5):
            for pairs in pairings(list(range(2*n))):
                best=ways=0
                for k in range(n+1):
                    for subset in combinations(pairs,k):
                        if not any(alternating(x,y) for x,y in combinations(subset,2)):
                            if k>best:
                                best,ways=k,0
                            ways+=1
                self.assertEqual(independent_count(dict(enumerate(pairs))),(best,ways))
                checked+=1
        self.assertEqual(checked,124)

if __name__=='__main__':
    unittest.main(verbosity=2)
