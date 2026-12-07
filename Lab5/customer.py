from __future__ import annotations

from abc import abstractmethod
from typing import final, TYPE_CHECKING

from interfaces import IAcct, IObserver

if TYPE_CHECKING:
    from atm import ATMController


class Customer(IObserver):

    def __init__(self, name: str, id: str, account_number: str,
                 atm: "ATMController") -> None:
        self.name = name
        self.id = id
        self.account_number = account_number
        self._atm = atm

    @final
    def update(self, account: IAcct, amount: int) -> None:
        if not self._should_withdraw(amount):
            return
        to_withdraw = self._calc_withdraw_amount(account.getBalance())
        if to_withdraw <= 0:
            return
        if self.withdraw(to_withdraw):
            self._after_withdraw(to_withdraw)

    def withdraw(self, amount: int) -> bool:
        return self._atm.handleWithdrawal(amount)

    def _should_withdraw(self, amount: int) -> bool:
        return True

    def _after_withdraw(self, withdrawn: int) -> None:
        pass

    @abstractmethod
    def _calc_withdraw_amount(self, balance: int) -> int: ...


class FullWithdrawalCustomer(Customer):

    def _calc_withdraw_amount(self, balance: int) -> int:
        return balance

    def _after_withdraw(self, withdrawn: int) -> None:
        print(f"[{self.name}] знято {withdrawn}")


class ReserveCustomer(Customer):

    def __init__(self, name: str, id: str, account_number: str,
                 atm: "ATMController", reserve: int) -> None:
        super().__init__(name, id, account_number, atm)
        self._reserve = reserve

    def _calc_withdraw_amount(self, balance: int) -> int:
        return max(0, balance - self._reserve)

    def _after_withdraw(self, withdrawn: int) -> None:
        print(f"[{self.name}] знято {withdrawn}, резерв {self._reserve} залишено")


class PercentCustomer(Customer):

    def __init__(self, name: str, id: str, account_number: str,
                 atm: "ATMController", percent: int) -> None:
        super().__init__(name, id, account_number, atm)
        self._percent = percent

    def _calc_withdraw_amount(self, balance: int) -> int:
        return balance * self._percent // 100