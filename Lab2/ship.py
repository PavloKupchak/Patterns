from dataclasses import dataclass
from containers import HeavyContainer, RefrigeratedContainer, LiquidContainer
from interfaces import IShip


@dataclass(frozen=True)
class ShipLimits:
    totalWeightCapacity: int
    maxNumberOfAllContainers: int
    maxNumberOfHeavyContainers: int
    maxNumberOfRefrigeratedContainers: int
    maxNumberOfLiquidContainers: int
    fuelConsumptionPerKM: float


class Ship(IShip):
    def __init__(self, ID, fuel, currentPort, totalWeightCapacity, maxNumberOfAllContainers,
                 maxNumberOfHeavyContainers, maxNumberOfRefrigeratedContainers,
                 maxNumberOfLiquidContainers, fuelConsumptionPerKM):
        if totalWeightCapacity <= 0 or fuelConsumptionPerKM <= 0:
            raise ValueError("Ship capacity and fuel consumption must be positive")
        if min(maxNumberOfAllContainers, maxNumberOfHeavyContainers,
               maxNumberOfRefrigeratedContainers, maxNumberOfLiquidContainers) < 0:
            raise ValueError("Container limits cannot be negative")
        self.ID = ID
        self.fuel = float(fuel)
        self.currentPort = currentPort
        self.limits = ShipLimits(totalWeightCapacity, maxNumberOfAllContainers,
                                 maxNumberOfHeavyContainers, maxNumberOfRefrigeratedContainers,
                                 maxNumberOfLiquidContainers, float(fuelConsumptionPerKM))
        self.containers = []
        self.currentPort.incomingShip(self)

    @property
    def totalWeightCapacity(self):
        return self.limits.totalWeightCapacity

    @property
    def maxNumberOfAllContainers(self):
        return self.limits.maxNumberOfAllContainers

    @property
    def maxNumberOfHeavyContainers(self):
        return self.limits.maxNumberOfHeavyContainers

    @property
    def maxNumberOfRefrigeratedContainers(self):
        return self.limits.maxNumberOfRefrigeratedContainers

    @property
    def maxNumberOfLiquidContainers(self):
        return self.limits.maxNumberOfLiquidContainers

    @property
    def fuelConsumptionPerKM(self):
        return self.limits.fuelConsumptionPerKM

    def consumptionPerKM(self):
        return self.fuelConsumptionPerKM + sum(item.consumption() for item in self.containers)

    def sailTo(self, port):
        if port.ID == self.currentPort.ID:
            return True
        required_fuel = self.currentPort.getDistance(port) * self.consumptionPerKM()
        if self.fuel + 1e-9 < required_fuel:
            return False
        old_port = self.currentPort
        old_port.outgoingShip(self)
        self.fuel = max(0.0, self.fuel - required_fuel)
        self.currentPort = port
        port.incomingShip(self)
        return True

    def reFuel(self, newFuel):
        if newFuel < 0:
            raise ValueError("Refuel amount cannot be negative")
        self.fuel += float(newFuel)

    def _fits(self, cont):
        all_containers = self.containers + [cont]
        if sum(item.weight for item in all_containers) > self.totalWeightCapacity:
            return False
        if self.maxNumberOfAllContainers and len(all_containers) > self.maxNumberOfAllContainers:
            return False
        heavy = sum(isinstance(item, HeavyContainer) for item in all_containers)
        refrigerated = sum(isinstance(item, RefrigeratedContainer) for item in all_containers)
        liquid = sum(isinstance(item, LiquidContainer) for item in all_containers)
        return (heavy <= self.maxNumberOfHeavyContainers and
                refrigerated <= self.maxNumberOfRefrigeratedContainers and
                liquid <= self.maxNumberOfLiquidContainers)

    def load(self, cont):
        if any(item.ID == cont.ID for item in self.containers):
            return False
        if not any(item.ID == cont.ID for item in self.currentPort.containers):
            return False
        if not self._fits(cont):
            return False
        self.currentPort.containers = [item for item in self.currentPort.containers if item.ID != cont.ID]
        self.containers.append(cont)
        self.containers.sort(key=lambda item: item.ID)
        return True

    def unLoad(self, cont):
        existing = next((item for item in self.containers if item.ID == cont.ID), None)
        if existing is None:
            return False
        self.containers.remove(existing)
        if all(item.ID != existing.ID for item in self.currentPort.containers):
            self.currentPort.containers.append(existing)
            self.currentPort.containers.sort(key=lambda item: item.ID)
        return True

    def getCurrentContainers(self):
        return sorted(self.containers, key=lambda item: item.ID)

    def closestReachablePort(self, ports):
        reachable = []
        for port in ports:
            if port.ID == self.currentPort.ID:
                continue
            required = self.currentPort.getDistance(port) * self.consumptionPerKM()
            if required <= self.fuel + 1e-9:
                reachable.append((self.currentPort.getDistance(port), port.ID, port))
        return min(reachable, default=(None, None, None))[2]
