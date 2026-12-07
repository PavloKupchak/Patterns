from __future__ import annotations

from interfaces import IAcct, IDB, IObserver, ISubject

class ATMController:

    def __init__(self, database: IDB) -> None:
        self._database = database
        self._myAccount: IAcct | None = None
        self._observer: IObserver | None = None

    def setObserver(self, observer: IObserver) -> None:
        self._observer = observer

    def handleLogin(self, accountID: str) -> bool:
        if self._myAccount is not None:
            self.handleLogout()
        account = self._database.login(accountID)
        if account is None:
            return False
        self._myAccount = account
        if self._observer is not None and isinstance(account, ISubject):
            account.attach(self._observer)
        return True

    def handleLogout(self) -> None:
        if self._myAccount is None:
            return
        if self._observer is not None and isinstance(self._myAccount, ISubject):
            self._myAccount.detach(self._observer)
        self._database.logout(self._myAccount)
        self._myAccount = None

    def handleBalanceRequest(self) -> int:
        return self._myAccount.getBalance() if self._myAccount else 0

    def handleWithdrawal(self, amount: int) -> bool:
        if self._myAccount is None:
            return False
        return self._myAccount.withdraw(amount)