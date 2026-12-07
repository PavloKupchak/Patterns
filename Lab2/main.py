import json
import sys
from pathlib import Path
from containers import Container, BasicContainer, HeavyContainer, RefrigeratedContainer, LiquidContainer
from port import Port
from ship import Ship


class PortSimulation:
    def __init__(self):
        self.ports = {}
        self.ships = {}
        self.containers = {}
        self.messages = []

    def run_operation(self, operation):
        action = operation["action"].lower()
        if action == "create_port":
            port_id = len(self.ports)
            self.ports[port_id] = Port(port_id, operation["lat"], operation["lon"])
            self.messages.append(f"Created port {port_id}")
        elif action == "create_container":
            container_id = len(self.containers)
            port = self.ports[operation["port"]]
            cont = Container.of(container_id, int(operation["weight"]), operation.get("type"))
            self.containers[container_id] = cont
            port.containers.append(cont)
            self.messages.append(f"Created {type(cont).__name__} {container_id}")
        elif action == "create_ship":
            ship_id = len(self.ships)
            self.ships[ship_id] = Ship(
                ship_id, operation["fuel"], self.ports[operation["port"]],
                operation["totalWeightCapacity"], operation["maxNumberOfAllContainers"],
                operation["maxNumberOfHeavyContainers"], operation["maxNumberOfRefrigeratedContainers"],
                operation["maxNumberOfLiquidContainers"], operation["fuelConsumptionPerKM"])
            self.messages.append(f"Created ship {ship_id}")
        elif action == "load":
            ship, cont = self.ships[operation["ship"]], self.containers[operation["container"]]
            self.messages.append(f"Load ship {ship.ID}, container {cont.ID}: {ship.load(cont)}")
        elif action == "unload":
            ship, cont = self.ships[operation["ship"]], self.containers[operation["container"]]
            self.messages.append(f"Unload ship {ship.ID}, container {cont.ID}: {ship.unLoad(cont)}")
        elif action == "sail":
            ship, destination = self.ships[operation["ship"]], self.ports[operation["port"]]
            if ship.sailTo(destination):
                self.messages.append(f"Ship {ship.ID} sailed to port {destination.ID}")
            else:
                nearest = ship.closestReachablePort(list(self.ports.values()))
                if nearest is not None:
                    ship.sailTo(nearest)
                    self.messages.append(f"Ship {ship.ID} could not reach port {destination.ID}; sailed to port {nearest.ID}")
                else:
                    self.messages.append(f"Ship {ship.ID} does not have enough fuel to sail")
        elif action == "refuel":
            ship = self.ships[operation["ship"]]
            ship.reFuel(operation["fuel"])
            self.messages.append(f"Ship {ship.ID} refueled")
        else:
            raise ValueError(f"Unknown action: {action}")

    @staticmethod
    def _container_groups(containers):
        groups = {
            "basic_container": [], "heavy_container": [],
            "refrigerated_container": [], "liquid_container": []
        }
        for cont in sorted(containers, key=lambda item: item.ID):
            if isinstance(cont, RefrigeratedContainer):
                groups["refrigerated_container"].append(cont.ID)
            elif isinstance(cont, LiquidContainer):
                groups["liquid_container"].append(cont.ID)
            elif isinstance(cont, HeavyContainer):
                groups["heavy_container"].append(cont.ID)
            elif isinstance(cont, BasicContainer):
                groups["basic_container"].append(cont.ID)
        return groups

    def to_json(self):
        result = {}
        for port in sorted(self.ports.values(), key=lambda item: item.ID):
            entry = {"lat": round(port.latitude, 2), "lon": round(port.longitude, 2)}
            entry.update(self._container_groups(port.containers))
            for ship in sorted((item for item in port.current), key=lambda item: item.ID):
                ship_entry = {"fuel_left": round(ship.fuel, 2)}
                ship_entry.update(self._container_groups(ship.getCurrentContainers()))
                entry[f"ship_{ship.ID}"] = ship_entry
            result[f"Port {port.ID}"] = entry
        return result

    def execute(self, operations):
        for operation in operations:
            self.run_operation(operation)
        return self.to_json()


def main():
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("input.json")
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("output.json")
    with input_path.open("r", encoding="utf-8") as file:
        operations = json.load(file)
    simulation = PortSimulation()
    result = simulation.execute(operations)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    for message in simulation.messages:
        print(message)


if __name__ == "__main__":
    main()
