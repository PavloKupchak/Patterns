"""Складання об'єктів: Customer <-> ATMController без циклічних імпортів."""
from account import Account
from atm import ATMController
from customer import FullWithdrawalCustomer, ReserveCustomer
from database import AccountDatabase


def build(customer_cls=FullWithdrawalCustomer, **kwargs):
    db = AccountDatabase()
    account = Account(balance=0)
    db.add("ACC1", account)
    atm = ATMController(db)
    customer = customer_cls("Ivan", "1", "ACC1", atm, **kwargs)
    atm.setObserver(customer)
    return db, account, atm, customer


if __name__ == "__main__":
    _, account, atm, _ = build(FullWithdrawalCustomer)
    atm.handleLogin("ACC1")
    account.deposit(500)
    print("Баланс:", atm.handleBalanceRequest())
    atm.handleLogout()
    account.deposit(300)
    print("Баланс без авторизації:", account.getBalance())

    _, account, atm, _ = build(ReserveCustomer, reserve=100)
    atm.handleLogin("ACC1")
    account.deposit(250)
    print("Баланс:", atm.handleBalanceRequest())
