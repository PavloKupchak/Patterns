import math
from interfaces import IPort


class Port(IPort):
    def __init__(self, ID, latitude, longitude):
        self.ID = ID
        self.latitude = float(latitude)
        self.longitude = float(longitude)
        self.containers = []
        self.history = []
        self.current = []

    def incomingShip(self, ship):
        if ship not in self.current:
            self.current.append(ship)
        if ship not in self.history:
            self.history.append(ship)

    def outgoingShip(self, ship):
        self.current = [item for item in self.current if item.ID != ship.ID]
        if all(item.ID != ship.ID for item in self.history):
            self.history.append(ship)

    def getDistance(self, other):
        earth_radius = 6371.0
        lat1 = math.radians(self.latitude)
        lat2 = math.radians(other.latitude)
        delta_lat = lat2 - lat1
        delta_lon = math.radians(other.longitude - self.longitude)
        a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
        return earth_radius * 2 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1 - a)))
