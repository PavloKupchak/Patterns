from __future__ import annotations

from interfaces import IAcct, IObserver, ISubject


class Account(IAcct, ISubject):

    def __init__(self, balance: int = 0) -> None:
        self._balance: int = balance
        self._observers: list[IObserver] = []

    def getBalance(self) -> int:
        return self._balance

    def withdraw(self, amount: int) -> bool:
        if amount <= 0 or amount > self._balance:
            return False
        self._balance -= amount
        return True

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("Сума зарахування має бути додатною")
        self._balance += amount
        self.notify(amount)

    # --- ISubject ---
    def attach(self, observer: IObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: IObserver) -> None:
        if observer in self._observers:        
            self._observers.remove(observer)

    def notify(self, amount: int) -> None:
        for observer in list(self._observers):
            if observer in self._observers:
                observer.update(self, amount)
