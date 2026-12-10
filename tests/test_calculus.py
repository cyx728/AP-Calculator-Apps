"""Run the actual calculator math modules against scoring guides and analytic cases."""
from pathlib import Path
import math
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "calculus" / "hp" / "BC Calculus.hpappdir"))
import bc_math as bc
import bc_plot
import bc_ref


class BCCalculusChecks(unittest.TestCase):
    def row(self, tool, params, label):
        return dict(bc.solve(tool, params)[0])[label]

    def test_2025_polar_area_and_slope(self):
        self.assertAlmostEqual(self.row(0, bc.TOOLS[0][2], "极坐标面积"), 2.066769, places=6)
        self.assertAlmostEqual(self.row(0, ("2*sin(t)^2", ".5", "0", "pi"), "极坐标面积"),
                               2.066769, places=6)
        self.assertAlmostEqual(self.row(5, bc.TOOLS[5][2], "切线斜率 f'(c)"), 1.031003, places=6)

    def test_2025_average_and_critical_point(self):
        self.assertAlmostEqual(self.row(1, bc.TOOLS[1][2], "函数平均值"), 2.778224, places=6)
        max_f, at, *_ = bc.solve(9, bc.TOOLS[9][2])[0]
        self.assertAlmostEqual(at[1], math.atan(math.sqrt(2)), places=6)
        self.assertAlmostEqual(max_f[1], 4/(3*math.sqrt(3)), places=6)

    def test_2024_particle_both_directions(self):
        p = list(bc.TOOLS[3][2])
        self.assertAlmostEqual(self.row(3,p,"总路程"),15.901715,places=6)
        p[2:]=["2","0","3","6"]
        self.assertAlmostEqual(self.row(3,p,"终点 y"),-1.173613,places=6)
        self.assertAlmostEqual(self.row(3,p,"总路程"),15.901715,places=6)

    def test_nonuniform_tables(self):
        self.assertAlmostEqual(self.row(2,bc.TOOLS[2][2],"左端和"),985)
        self.assertAlmostEqual(self.row(2,bc.TOOLS[2][2],"梯形估算"),895.5)
        self.assertAlmostEqual(self.row(2,("60,90,120,135",".1,.15,.1,.05"),"右端和"),8.25)
        for bad in (("0,2,1","1,2,3"),("0,1","3"),("1,1","1,2")):
            with self.assertRaises(ValueError):
                bc.solve(2,bad)

    def test_roots_tangencies_poles_and_endpoints(self):
        rs=bc.roots(bc.expression("(x+0.35)^2*(x-0.7)"),-1,1)
        self.assertEqual(len(rs),2)
        self.assertAlmostEqual(rs[0],-.35,places=6)
        self.assertAlmostEqual(rs[1],.7,places=6)
        self.assertEqual(bc.roots(bc.expression("1/(x-.123)"),-1,1),[])
        rs=bc.roots(math.sin,0,math.pi)
        self.assertEqual(len(rs),2)
        self.assertAlmostEqual(rs[-1],math.pi)

    def test_oriented_integrals_and_crossing_curves(self):
        self.assertAlmostEqual(self.row(1,("x","2","0","3"),"最终量"),1)
        self.assertEqual(self.row(1,("x","2","2","3"),"函数平均值"),None)
        self.assertAlmostEqual(self.row(6,("x","0","-1","1"),"几何面积"),1)
        self.assertAlmostEqual(self.row(0,("-2","0","0","pi"),"极坐标面积"),2*math.pi)

    def test_volumes_and_polar_arc(self):
        for shape,want in [(1,math.pi),(2,1),(3,math.pi/8),(4,.5)]:
            self.assertAlmostEqual(self.row(7,(str(shape),"1","0","0","1"),"体积"),want)
        self.assertAlmostEqual(self.row(8,("2","0","pi","pi/2"),"弧长"),2*math.pi)

    def test_expression_and_errors(self):
        self.assertAlmostEqual(bc.expression("-2^2+2sin(π/2)+(2)(3)+1e-3")(0),4.001)
        for bad in ("", "x+", "abc(x)", "sin x", "x//2", "2..1", "__import__('os')"):
            with self.assertRaises((ValueError,SyntaxError)):
                bc.expression(bad)
        with self.assertRaises(ValueError): bc.deriv(abs,0)
        with self.assertRaises(ValueError): bc.solve(7,("1","1","2","0","1"))

    def test_all_plot_views(self):
        for i, tool in enumerate(bc.TOOLS):
            rows,data=bc.solve(i,tool[2])
            self.assertTrue(rows)
            for variant in (range(3) if i==2 else [2]):
                paths,_,_,bounds,equal,_=bc_plot.scene(i,data,variant)
                self.assertTrue(paths)
                x0,x1,y0,y1=bc_plot.window(bounds,equal,262,126)
                self.assertLess(x0,x1)
                self.assertLess(y0,y1)
                if equal: self.assertAlmostEqual((x1-x0)/262,(y1-y0)/126)

    def test_reference_values(self):
        self.assertEqual(len(bc_ref.ANGLES),17)
        for i,(deg,rad,_) in enumerate(bc_ref.ANGLES):
            angle=math.radians(deg)
            self.assertAlmostEqual(bc.number(rad),angle)
            s,c=math.sin(angle),math.cos(angle)
            def over(a,b):
                return a/b if abs(b)>1e-10 else None
            expected=(s,c,over(s,c),over(1,s),over(1,c),over(c,s))
            for exact,wanted in zip(bc_ref.angle_values(i),expected):
                if wanted is None:
                    self.assertEqual(exact,"未定义")
                else:
                    expr=exact.replace("√2","sqrt(2)").replace("√3","sqrt(3)")
                    self.assertAlmostEqual(bc.number(expr),wanted)
        for name,source,cards in bc_ref.FORMULAS:
            self.assertTrue(name and source and cards)
            self.assertTrue(all(2<=len(card)<=7 for card in cards))


if __name__=="__main__":
    unittest.main(verbosity=2)
