import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from housing_model import prepare,evaluate,synthetic_inputs,FEATURES,TARGET

class TestModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z,cls.f=synthetic_inputs()
    def test_scope(self):
        d,n=prepare(self.z,self.f,"ten",1)
        self.assertEqual(n,10)
        self.assertTrue(d.DATE.is_monotonic_increasing)
        self.assertFalse(d[FEATURES+[TARGET]].isna().any().any())
    def test_lag(self):
        d0,_=prepare(self.z,self.f,"ten",0)
        d1,_=prepare(self.z,self.f,"ten",1)
        self.assertNotEqual(d0.Mortgage_Rate.iloc[0],d1.Mortgage_Rate.iloc[0])
    def test_missing_geography(self):
        with self.assertRaises(ValueError):
            prepare(self.z.iloc[:-1],self.f,"ten")
    def test_models(self):
        d,_=prepare(self.z,self.f,"ten",1)
        scores,test,split=evaluate(d)
        self.assertEqual(len(scores),3)
        self.assertEqual(len(test),len(d)-split)
        self.assertTrue(d.DATE.iloc[split-1]<test.DATE.iloc[0])

if __name__=="__main__":
    unittest.main()
