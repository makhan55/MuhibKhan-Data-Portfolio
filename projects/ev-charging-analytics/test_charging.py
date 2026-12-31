import sys
import unittest
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from charging import Curve, exact_minutes, simulate, models, metrics, read_curve

class ChargingTests(unittest.TestCase):
    def setUp(self):
        self.curve = Curve((0, 100), (150., 50.))
    def test_constant(self):
        c = Curve((0,100),(150.,150.))
        expected = 60*85*.7/(.95*150)
        self.assertAlmostEqual(exact_minutes(c,10,80),expected,places=10)
        self.assertAlmostEqual(simulate(c,10,80)[-1][0],expected,places=8)
    def test_rk4_matches_integral(self):
        self.assertLess(abs(simulate(self.curve,10,90)[-1][0]-exact_minutes(self.curve,10,90)),.001)
    def test_cap(self):
        self.assertGreater(exact_minutes(self.curve,10,90,cap=60),exact_minutes(self.curve,10,90))
        self.assertAlmostEqual(simulate(self.curve,10,90,cap=60)[-1][0],exact_minutes(self.curve,10,90,cap=60),places=4)
    def test_zero_window(self):
        self.assertEqual(simulate(self.curve,40,40),[(0.,40.)])
        self.assertEqual(exact_minutes(self.curve,40,40),0)
    def test_bad_input(self):
        for args in [(70,30),(0,110)]:
            with self.assertRaises(ValueError):
                simulate(self.curve,*args)
    def test_metrics(self):
        self.assertEqual(metrics([1,3],[2,2])['mae_min'],1)
    def test_parse_valid_synthetic_csv(self):
        path = Path(__file__).resolve().parent/'synthetic-charging-curve.csv'
        curve = read_curve(path)
        self.assertEqual(len(curve.soc),101)
        self.assertEqual(curve.minutes[0],0)
    def test_reject_incomplete_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'bad.csv'
            p.write_text('soc_percent,charger_power_kw,total_time_hms,energy_into_battery_kwh\n0,120,00:00:00,0\n')
            with self.assertRaises(ValueError):
                read_curve(p)
    def test_anchors(self):
        self.assertEqual(len(models(self.curve)['reduced'].soc),11)

if __name__ == '__main__':
    unittest.main()
