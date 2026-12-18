import unittest

from farmer import compare, read_instance


class FarmerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read_instance()
        cls.shared, cls.informed, cls.perfect, cls.vpi = compare(cls.data)

    def test_shared_plan(self):
        for actual, expected in zip(self.shared.acres, (170, 80, 250)):
            self.assertAlmostEqual(actual, expected)
        self.assertAlmostEqual(self.shared.profit, 108390)
        self.assertAlmostEqual(self.shared.purchases["pessimistic"][1], 48)

    def test_information_value(self):
        profits = {"optimistic": 503000 / 3, "expected": 118600, "pessimistic": 59950}
        for scenario, profit in profits.items():
            self.assertAlmostEqual(self.informed[scenario].profit, profit)
        self.assertAlmostEqual(self.perfect, 115405.56, places=2)
        self.assertAlmostEqual(self.vpi, 7015.56, places=2)

    def test_harvest_balances(self):
        for plan in [self.shared, *self.informed.values()]:
            self.assertLessEqual(sum(plan.acres), 500 + 1e-6)
            for s, sales in plan.sales.items():
                yields = self.data[s.title() + "Yield"]
                for i in range(2):
                    available = plan.acres[i] * yields[i] + plan.purchases[s][i] - sales[i]
                    self.assertGreaterEqual(available, self.data["Demand"][i] - 1e-6)
                self.assertLessEqual(sales[2] + sales[3], plan.acres[2] * yields[2] + 1e-6)
                self.assertLessEqual(sales[2], 6000 + 1e-6)
