"""Інтерфейси системи банкомата (без залежностей від конкретних класів)."""
from __future__ import annotations

from abc import ABC, abstractmethod


class IAcct(ABC):
    @abstractmethod
    def getBalance(self) -> int: ...

    @abstractmethod
    def withdraw(self, amount: int) -> bool: ...

    @abstractmethod
    def deposit(self, amount: int) -> None: ...


class IObserver(ABC):
    @abstractmethod
    def update(self, account: IAcct, amount: int) -> None: ...


class ISubject(ABC):
    @abstractmethod
    def attach(self, observer: IObserver) -> None: ...

    @abstractmethod
    def detach(self, observer: IObserver) -> None: ...

    @abstractmethod
    def notify(self, amount: int) -> None: ...


class IDB(ABC):
    @abstractmethod
    def login(self, accountID: str) -> IAcct | None: ...

    @abstractmethod
    def logout(self, a: IAcct) -> None: ...
