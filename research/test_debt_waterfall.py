import unittest
from debt_waterfall import Tranche, waterfall

class WaterfallTests(unittest.TestCase):
    def test_seniority(self):
        r=waterfall([Tranche("senior",100,.08,0,1),Tranche("mezz",50,.04,.1,2)],8,120,5)
        self.assertAlmostEqual(r["tranches"]["senior"]["recovery"],100)
        self.assertAlmostEqual(r["tranches"]["mezz"]["claim"],57)
        self.assertAlmostEqual(r["tranches"]["mezz"]["recovery"],15)
        self.assertAlmostEqual(r["cash_interest_shortfall"],2)
    def test_equal_rank(self):
        r=waterfall([Tranche("a",100,0,0,1),Tranche("b",50,0,0,1)],0,75)
        self.assertAlmostEqual(r["tranches"]["a"]["recovery"],50)
        self.assertAlmostEqual(r["tranches"]["b"]["recovery"],25)
    def test_surplus(self):
        r=waterfall([Tranche("a",100,.1,0,1)],15,130)
        self.assertAlmostEqual(r["residual_equity"],30)
        self.assertAlmostEqual(r["residual_operating_cash"],5)

if __name__=="__main__":
    unittest.main()
