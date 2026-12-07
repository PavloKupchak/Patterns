from abc import ABC, abstractmethod


class Container(ABC):
    def __init__(self, ID, weight):
        if not isinstance(ID, int) or ID < 0:
            raise ValueError("Container ID must be a non-negative integer")
        if not isinstance(weight, int) or weight <= 0:
            raise ValueError("Container weight must be a positive integer")
        self.ID = ID
        self.weight = weight

    @abstractmethod
    def consumption(self):
        raise NotImplementedError

    @classmethod
    def of(cls, ID, weight, type_marker=None):
        if type_marker == "R":
            return RefrigeratedContainer(ID, weight)
        if type_marker == "L":
            return LiquidContainer(ID, weight)
        if weight <= 3000:
            return BasicContainer(ID, weight)
        return HeavyContainer(ID, weight)

    def equals(self, other):
        return type(self) is type(other) and self.ID == other.ID and self.weight == other.weight

    def __eq__(self, other):
        return isinstance(other, Container) and self.equals(other)

    def __hash__(self):
        return hash((type(self), self.ID, self.weight))


class BasicContainer(Container):
    def __init__(self, ID, weight):
        if weight > 3000:
            raise ValueError("BasicContainer weight cannot exceed 3000")
        super().__init__(ID, weight)

    def consumption(self):
        return self.weight * 2.5


class HeavyContainer(Container):
    def __init__(self, ID, weight):
        if weight <= 3000:
            raise ValueError("HeavyContainer weight must exceed 3000")
        super().__init__(ID, weight)

    def consumption(self):
        return self.weight * 3.0


class RefrigeratedContainer(HeavyContainer):
    def __init__(self, ID, weight):
        Container.__init__(self, ID, weight)

    def consumption(self):
        return self.weight * 5.0


class LiquidContainer(HeavyContainer):
    def __init__(self, ID, weight):
        Container.__init__(self, ID, weight)

    def consumption(self):
        return self.weight * 4.0
