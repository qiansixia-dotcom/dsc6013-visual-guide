import hashlib
import json
import math
import unittest
from pathlib import Path

import build


ROOT=Path(__file__).resolve().parent


class CalculationTests(unittest.TestCase):
    def test_visual_semantics_and_knowledge(self):
        data=json.loads((ROOT/'data.js').read_text().removeprefix('window.COURSE = ').removesuffix(';\n'))
        for question in data['questions']:
            self.assertGreaterEqual(len(question['knowledge']['formulas']),2)
            self.assertGreaterEqual(len(question['knowns']),3)
            self.assertGreater(len(question['whyMethod']),20)
            self.assertTrue(question['firstMove'])
            self.assertGreater(len(question['translation']),20)
            self.assertGreaterEqual(len(question['calculationFlow']),2)
            for step in question['calculationFlow']:
                self.assertTrue(step['title'])
                self.assertTrue(step['calculation'])
                self.assertTrue(step['reason'])
            for formula in question['knowledge']['formulas']:
                self.assertTrue(formula['tex'])
                self.assertGreater(len(formula['plain']),20)
            chart=question['chart']
            if chart['type']=='timeline':
                self.assertEqual(len(chart['cash']),len(chart['times']))
                self.assertTrue(all(future>=present for future,present in zip(chart['cash'],chart['present'])))
            if chart['type']=='centroid':
                self.assertAlmostEqual(sum(chart['weights']),1)
                self.assertAlmostEqual(chart['center'],build.mac)
            if chart['type']=='heatmap':
                for row in chart['values']:
                    self.assertAlmostEqual(sum(row),100)

    def test_complete_source_coverage(self):
        audit=json.loads((ROOT/'audit.json').read_text())
        self.assertEqual(audit['question_count'],36)
        self.assertEqual(audit['pages'],7)
        self.assertEqual(len(set(audit['question_ids'])),36)
        source=Path.home()/'Desktop/DSC 6013 Reference Materials (1).pdf'
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),audit['pdf_sha256'])
        data=json.loads((ROOT/'data.js').read_text().removeprefix('window.COURSE = ').removesuffix(';\n'))
        for question in data['questions']:
            self.assertTrue(question['pages'],question['id'])
            self.assertTrue(question['original'],question['id'])
            self.assertEqual(len(question['steps']),3)
            for page in question['pages']:
                self.assertTrue((ROOT/f'assets/pages/page-{page}.png').is_file())

    def test_expanded_intermediates_and_warrant_boundary(self):
        data=json.loads((ROOT/'data.js').read_text().removeprefix('window.COURSE = ').removesuffix(';\n'))
        items={question['id']:question for question in data['questions']}
        for identifier,count in [('Q2-1',6),('Q2-2',6),('Q3-1',7),('Q4-2',3),('Q4-5',4)]:
            self.assertEqual(len(items[identifier]['expandedCalculation']),count)
        self.assertAlmostEqual(sum(time*weight for time,weight in zip(build.times,build.weights)),build.mac)
        numerator=sum(index*(index+1)*value for index,value in enumerate(build.present,1))
        self.assertAlmostEqual(numerator/(build.p0*4*1.025**2),build.convexity)
        self.assertAlmostEqual((819000+(45000/.78)*.78)/5760000,.15)
        self.assertLess((819000+45000*.78)/5760000,.15)

    def test_bond_cashflows_and_inverse(self):
        self.assertAlmostEqual(build.annual,1051.5419397449575,places=8)
        self.assertAlmostEqual(build.bond(build.ytm,1000,.06,3,1),950,places=8)
        self.assertAlmostEqual(sum(build.present),build.p0,places=10)
        self.assertAlmostEqual(sum(build.weights),1,places=10)
        self.assertLess(build.mac,3)

    def test_derivatives_independent_central_difference(self):
        step=.0001
        price=build.bond(.05)
        first=(build.bond(.05+step)-build.bond(.05-step))/(2*step)
        second=(build.bond(.05+step)+build.bond(.05-step)-2*price)/step**2
        self.assertAlmostEqual(-first/price,build.duration,places=6)
        self.assertAlmostEqual(second/price,build.convexity,places=5)
        self.assertLess(abs(build.corrected-build.actual_change),abs(build.duration_change-build.actual_change))

    def test_var_units_euler_and_stress(self):
        self.assertAlmostEqual(build.component_a+build.component_b,build.var,places=6)
        dollar_sigma=math.sqrt((build.amount_a*.015)**2+(build.amount_b*.02)**2+2*.4*build.amount_a*build.amount_b*.015*.02)
        self.assertAlmostEqual(dollar_sigma*math.sqrt(10)*build.z99,build.var,places=6)
        self.assertGreater(build.stress_var,build.var)
        self.assertAlmostEqual(build.var,461382.8795028127,places=5)
        self.assertTrue(0<build.insolvency<.01)

    def test_raroc_boundary_solutions(self):
        net=(build.gross-build.pd*build.max_lgd*build.ead)*(1-build.tax)
        self.assertAlmostEqual(net/build.capital,.15,places=10)
        self.assertAlmostEqual(build.net/(build.ead*build.max_duration*build.shock),.15,places=10)
        self.assertAlmostEqual((build.net+build.extra*(1-build.tax))/build.capital,.15,places=10)

    def test_credit_probability_and_recovery_timing(self):
        self.assertTrue(0<build.cp1<build.cp2<1)
        self.assertAlmostEqual((1-build.cp1)*(1-build.conditional),1-build.cp2,places=12)
        price=build.rf2*(1-build.cp2)+.4*(build.rf1*build.cp1+build.rf2*(build.cp2-build.cp1))
        self.assertAlmostEqual(price,build.bbb2,places=12)
        self.assertAlmostEqual(build.rf2*(1-.6*build.cp2_maturity),build.bbb2,places=12)
        self.assertAlmostEqual(.058+.8267+.071+.017+.0273,1,places=12)

    def test_forward_rates_reconstruct_spots(self):
        for rating,state in build.states.items():
            s1,s2,s3=build.curves[rating]
            self.assertAlmostEqual((1+s1)*(1+state['f12']),(1+s2)**2,places=12)
            self.assertAlmostEqual((1+s1)*(1+state['f13'])**2,(1+s3)**3,places=12)
        self.assertGreater(build.states['A']['value'],build.states['BBB']['value'])
        self.assertGreater(build.states['BBB']['value'],build.states['B']['value'])


if __name__=='__main__':
    unittest.main(verbosity=2)
