from abc import ABC, abstractmethod


class IPort(ABC):
    @abstractmethod
    def incomingShip(self, ship):
        raise NotImplementedError

    @abstractmethod
    def outgoingShip(self, ship):
        raise NotImplementedError


class IShip(ABC):
    @abstractmethod
    def sailTo(self, port):
        raise NotImplementedError

    @abstractmethod
    def reFuel(self, newFuel):
        raise NotImplementedError

    @abstractmethod
    def load(self, cont):
        raise NotImplementedError

    @abstractmethod
    def unLoad(self, cont):
        raise NotImplementedError
