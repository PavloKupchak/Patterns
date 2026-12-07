import unittest
from containers import Container, BasicContainer, HeavyContainer, RefrigeratedContainer, LiquidContainer
from port import Port
from ship import Ship
from main import PortSimulation


class ContainerTests(unittest.TestCase):
    def test_factory_selects_type(self):
        self.assertIsInstance(Container.of(0, 3000), BasicContainer)
        self.assertIsInstance(Container.of(1, 3001), HeavyContainer)
        self.assertIsInstance(Container.of(2, 1000, "R"), RefrigeratedContainer)
        self.assertIsInstance(Container.of(3, 1000, "L"), LiquidContainer)

    def test_consumption_and_equality(self):
        self.assertEqual(BasicContainer(0, 1000).consumption(), 2500)
        self.assertEqual(HeavyContainer(1, 4000).consumption(), 12000)
        self.assertEqual(RefrigeratedContainer(2, 1000).consumption(), 5000)
        self.assertEqual(LiquidContainer(3, 1000).consumption(), 4000)
        self.assertTrue(BasicContainer(0, 1000).equals(BasicContainer(0, 1000)))
        self.assertFalse(BasicContainer(0, 1000).equals(HeavyContainer(0, 4000)))


class PortAndShipTests(unittest.TestCase):
    def setUp(self):
        self.port_a = Port(0, 46.48, 30.73)
        self.port_b = Port(1, 46.38, 30.65)

    def test_distance_and_ship_history(self):
        self.assertGreater(self.port_a.getDistance(self.port_b), 0)
        ship = Ship(0, 100000, self.port_a, 5000, 3, 1, 1, 1, 1)
        self.assertIn(ship, self.port_a.current)
        self.assertTrue(ship.sailTo(self.port_b))
        self.assertNotIn(ship, self.port_a.current)
        self.assertIn(ship, self.port_a.history)
        self.assertIn(ship, self.port_b.current)
        self.assertEqual(len(self.port_a.history), 1)

    def test_load_constraints_and_unload(self):
        ship = Ship(0, 100000, self.port_a, 4000, 2, 1, 1, 1, 1)
        basic = BasicContainer(0, 2000)
        heavy = HeavyContainer(1, 3500)
        self.port_a.containers.extend([basic, heavy])
        self.assertTrue(ship.load(basic))
        self.assertFalse(ship.load(heavy))
        self.assertTrue(ship.unLoad(basic))
        self.assertIn(basic, self.port_a.containers)

    def test_sorted_current_containers(self):
        ship = Ship(0, 100000, self.port_a, 6000, 3, 1, 0, 0, 1)
        a, b = BasicContainer(5, 1000), BasicContainer(2, 1000)
        self.port_a.containers.extend([a, b])
        ship.load(a)
        ship.load(b)
        self.assertEqual([item.ID for item in ship.getCurrentContainers()], [2, 5])

    def test_insufficient_fuel(self):
        ship = Ship(0, 0, self.port_a, 5000, 2, 1, 0, 0, 1)
        self.assertFalse(ship.sailTo(self.port_b))

    def test_simulation_output(self):
        simulation = PortSimulation()
        result = simulation.execute([
            {"action": "create_port", "lat": 46.48, "lon": 30.73},
            {"action": "create_container", "port": 0, "weight": 1000},
            {"action": "create_ship", "port": 0, "fuel": 1000, "totalWeightCapacity": 2000,
             "maxNumberOfAllContainers": 1, "maxNumberOfHeavyContainers": 0,
             "maxNumberOfRefrigeratedContainers": 0, "maxNumberOfLiquidContainers": 0,
             "fuelConsumptionPerKM": 1},
            {"action": "load", "ship": 0, "container": 0}
        ])
        self.assertEqual(result["Port 0"]["ship_0"]["basic_container"], [0])


if __name__ == "__main__":
    unittest.main()
