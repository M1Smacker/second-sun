"""Adversarial and independent numerical checks, output only under 056."""
import importlib
import itertools
import json
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
G=importlib.import_module('056_grader')
E,P,A=G.Event,G.Plant,G.Alert


class GraderChecks(unittest.TestCase):
    def alert(self,center=1.,sign='native',vetted=True,lane='stock',evidence=None):
        return A('host',sign,lane,'a',10.,tuple(evidence or [E('visit',center,6.)]),vetted,3 if lane=='stack' else 0)

    def test_host_maximum_mutation(self):
        truth=[P('plant',E('visit',1.,6.),.001)]
        unrelated=self.alert(3.)
        fair=G.credit([unrelated],truth,'host','native')['events']
        broken_host_credit=int(bool([unrelated]))*len(truth)
        self.assertEqual((fair,broken_host_credit),(0,1))

    def test_plant_width_not_alert_width(self):
        p=P('p',E('visit',1.,3.),.001)
        self.assertFalse(G.match(E('visit',1.1,24.),p))
        self.assertTrue(G.match(E('visit',1.+3/48,1.),p))
        self.assertFalse(G.match(E('other',1.,3.),p))

    def test_zero_depth_and_vetting(self):
        a=self.alert()
        self.assertEqual(G.attribute(a,[P('p',E('visit',1.,6.),0.)]),frozenset())
        self.assertEqual(G.attribute(self.alert(vetted=False),[P('p',E('visit',1.,6.),.001)]),frozenset())

    def test_duplicate_alerts_do_not_double_count(self):
        self.assertEqual(G.credit([self.alert(),self.alert()], [P('p',E('visit',1.,6.),.001)],'host','native')['events'],1)

    def test_sign_host_guards(self):
        for host,sign in [('other','native'),('host','flipped')]:
            with self.assertRaises(ValueError):
                G.credit([self.alert()],[],host,sign)

    def test_wrong_stack_anchor_refused(self):
        truth=[P('p1',E('visit',1.,3.),.001),P('p2',E('visit',2.,3.),.001)]
        a=self.alert(lane='stack',evidence=[E('visit',1.,3.),E('visit',4.,3.)])
        self.assertFalse(G.attribute(a,truth))

    def test_stack_distinct_truth_required(self):
        a=self.alert(lane='stack',evidence=[E('visit',1.,3.),E('visit',1.01,3.)])
        self.assertFalse(G.attribute(a,[P('p',E('visit',1.,3.),.001)]))

    def test_stack_later_support_separate(self):
        truth=[P('p1',E('v1',1.,3.),.001),P('p2',E('v2',2.,3.),.001),P('p3',E('v3',3.,3.),.001)]
        a=self.alert(lane='stack',evidence=[p.event for p in truth])
        self.assertEqual(G.attribute(a,truth),frozenset(p.key for p in truth))
        row=G.credit([a],truth,'host','native')
        self.assertEqual(row['alerts'][0]['aliases'],3)

    def test_one_to_one_against_bruteforce(self):
        # Overlapping matching neighborhoods need augmenting paths, not greedy.
        count=0
        for ts in itertools.product((.95,1.,1.05),repeat=3):
            truth=[P(str(i),E('visit',t,3.),.001) for i,t in enumerate(ts)]
            evidence=[E('visit',.98,3.),E('visit',1.04,3.)]
            a=self.alert(lane='stack',evidence=evidence)
            expected=any(all(G.match(evidence[i],truth[j]) for i,j in enumerate(pair))
                         for pair in itertools.permutations(range(3),2))
            self.assertEqual(bool(G.attribute(a,truth)),expected)
            count+=1
        self.assertEqual(count,27)

    def test_strict_ties_and_event_budget(self):
        scores=[10.,10.,9.,8.]
        for budget in range(6):
            cut=G.strict_cut(scores,budget)
            self.assertLessEqual(sum(x>cut for x in scores),budget)
        self.assertEqual(G.strict_cut(scores,1),10.)
        self.assertEqual(G.strict_cut([],2),float('inf'))

    def test_interval_against_independent_scipy(self):
        from scipy.stats import beta
        for n in (1,50,149,150,253,400):
            for k in sorted({0,min(n,1),min(n,4),n//2,n}):
                expected=1. if k==n else float(beta.ppf(.95,k+1,n-k))
                self.assertAlmostEqual(G.binomial_upper(k,n),expected,places=12)
        self.assertGreater(G.binomial_upper(0,148),.02)
        self.assertLess(G.binomial_upper(0,149),.02)

    def test_missing_hosts_fail_closed(self):
        gate=G.alarm_gate(set(),set(),set(range(149)),set(range(150)))
        self.assertFalse(gate['passed'])
        self.assertTrue(G.alarm_gate(set(),set(),set(range(149)),set(range(149)))['passed'])
        self.assertFalse(G.alarm_gate(set(),{0},set(range(149)),set(range(149)))['passed'])
        self.assertFalse(G.alarm_gate(set(),set(),set(),set())['passed'])

    def test_bad_scores_and_events_refused(self):
        for s in (float('nan'),float('inf')):
            with self.assertRaises(ValueError): self.alert(center=s)
            with self.assertRaises(ValueError): G.strict_cut([s],1)
        with self.assertRaises(ValueError): E('visit',1.,0.)
        with self.assertRaises(ValueError): G.lane_tail(1.,[])
        with self.assertRaises(ValueError): G.binomial_upper(0,0)

    def test_bins(self):
        self.assertEqual(G.bin_label(10.,(5,10,14,20,27.4)),'[10,14)')
        self.assertEqual(G.bin_label(None,(10,12,14)),'missing')

    def test_calibrate_vetted_events_before_budget(self):
        B=importlib.import_module('056_bench')
        controls=[]
        for i in range(400):
            result={}
            for sign in ('native','flipped'):
                common=dict(host='fixture',sign=sign,lane='stock',aliases=0,
                            evidence=[dict(visit='visit',center=1.,width_h=3.)])
                result[sign]=[{**common,'key':'good','score':7+i/400,'vetted':True},
                              {**common,'key':'unvetted','score':1000.,'vetted':False}]
            controls.append(result)
        policy=B.calibrate(controls)
        for sign in ('native','flipped'):
            self.assertEqual(policy[sign]['budget'],34)
            self.assertLess(policy[sign]['stock_cut'],8.)
            self.assertEqual(len(policy[sign]['lanes']['stock']),400)
            self.assertEqual(sum(len(B.select(r,sign,policy)[0]) for r in controls),34)
            self.assertEqual(sum(len(B.select(r,sign,policy)[1]) for r in controls),34)


if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(GraderChecks)
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    out=HERE.parents[2]/'data/astra/056/grader-checks.json'
    out.write_text(json.dumps(dict(tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
                   host_credit_mutation=dict(correct=0,broken=1),
                   independent_reference='scipy.stats.beta quantiles and exhaustive bipartite assignments'),indent=2),encoding='utf-8')
    sys.exit(not result.wasSuccessful())
