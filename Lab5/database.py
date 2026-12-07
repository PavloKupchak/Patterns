from __future__ import annotations

from interfaces import IAcct, IDB

class AccountDatabase(IDB):
    def __init__(self) -> None:
        self._all_accounts: dict[str, IAcct] = {}

    def add(self, accountID: str, account: IAcct) -> None:
        self._all_accounts[accountID] = account

    def login(self, accountID: str) -> IAcct | None:
        return self._all_accounts.get(accountID)

    def logout(self, a: IAcct) -> None:
        pass