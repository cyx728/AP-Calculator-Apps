import json
import math
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"shared"))
from subjects import STATS,CHEM
from subject_math import solve,tcdf,chitail,quantile,binpdf

def answer(spec,params,index=0):
    return solve(spec,[str(x) for x in params])[0][index][1]

class SubjectTests(unittest.TestCase):
    def test_every_default(self):
        for spec in STATS+CHEM:
            with self.subTest(spec[0]):
                rows,_=solve(spec,[f[2] for f in spec[1]])
                self.assertTrue(all(math.isfinite(v) for _,v in rows))

    def test_inference_and_distributions(self):
        self.assertAlmostEqual(tcdf(2.22813885196494,10),.975,places=10)
        self.assertAlmostEqual(quantile(.975,lambda t:tcdf(t,24)),2.0638985616,places=9)
        self.assertAlmostEqual(chitail(5.991464547,2),.05,places=9)
        self.assertAlmostEqual(binpdf(10,.5,5),252/1024)
        self.assertAlmostEqual(answer(STATS[0],[56,100,.5,.95],1),1.2)
        self.assertAlmostEqual(answer(STATS[3],["3,5,8,9","4,7,10,12",0,.95]),2)
        self.assertAlmostEqual(answer(STATS[6],["1,2,3,4,5","2,4,5,4,7",.95],1),1)

    def test_chemistry_units_and_bounds(self):
        # A 10.0 mL aliquot consumes 16.0 mL of 0.0550 M base, one equivalent.
        self.assertAlmostEqual(answer(CHEM[2],[1,1,.055,16,10]),.088)
        self.assertAlmostEqual(answer(CHEM[1],[.5,25,100],1),.125)
        self.assertAlmostEqual(answer(CHEM[6],[100,4.184,20,25,.1],2),-20.92)
        self.assertAlmostEqual(answer(CHEM[8],[.34,-.76,2,1,298.15],1),1.10)
        for spec,vals in ((STATS[0],[12,8,.5,.95]),(STATS[2],[20,-1,5,0,.95]),
                          (CHEM[1],[1,100,20]),(CHEM[5],[1,2,-3])):
            with self.assertRaises(ValueError):answer(spec,vals)

    def test_elements_and_radius_definitions(self):
        data=json.loads((ROOT/"shared"/"elements.json").read_text(encoding="utf-8"))
        self.assertEqual([e[0] for e in data],list(range(1,119)))
        self.assertEqual(len({(e[4],e[5]) for e in data}),118)
        fields=dict(data[10][6])
        self.assertEqual(fields["原子半径 Slater / pm"],"180")
        self.assertEqual(fields["共价半径 Cordero / pm"],"166")
        self.assertTrue(any(k.startswith("Na1+ 配位 VI ") and v=="102 pm" for k,v in data[10][6]))
        self.assertEqual(dict(data[-1][6])["原子半径 Slater / pm"],"未收录")

if __name__=="__main__":unittest.main()
