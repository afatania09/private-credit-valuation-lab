import unittest
from lbo_credit_screen import Year, screen

class ScreenTests(unittest.TestCase):
    def test_cash_sweep(self):
        result=screen(100,60,.1,5,[Year(100,.2,2,1,1)],5)
        self.assertFalse(result["default"])
        self.assertAlmostEqual(result["years"][0]["debt"],50)
        self.assertAlmostEqual(result["equity_proceeds"],50)
        self.assertAlmostEqual(result["irr"],.25)

    def test_shortfall(self):
        result=screen(100,60,.1,5,[Year(100,.05,2,1,1)],5)
        self.assertTrue(result["default"])
        self.assertEqual(result["years"][0]["shortfall"],10)
        self.assertIsNone(result["irr"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            screen(100,100,.1,5,[Year(100,.2,2,1,1)])

if __name__ == "__main__":
    unittest.main()
