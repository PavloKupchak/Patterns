import unittest

from account import Account
from customer import FullWithdrawalCustomer, PercentCustomer, ReserveCustomer, Customer
from interfaces import IObserver
from main import build


class Spy(IObserver):
    def __init__(self):
        self.calls = []

    def update(self, account, amount):
        self.calls.append(amount)


class TestObserver(unittest.TestCase):
    def test_deposit_notifies(self):
        a, s = Account(), Spy()
        a.attach(s); a.deposit(10)
        self.assertEqual(s.calls, [10])

    def test_double_attach_no_duplicate(self):
        a, s = Account(), Spy()
        a.attach(s); a.attach(s); a.deposit(10)
        self.assertEqual(s.calls, [10])

    def test_detach_unknown_ok(self):
        Account().detach(Spy())

    def test_withdraw_no_notify(self):
        a, s = Account(100), Spy()
        a.attach(s); a.withdraw(50)
        self.assertEqual(s.calls, [])

    def test_detach_during_notify(self):
        a = Account()
        order = []

        class SelfDetach(IObserver):
            def update(self, acc, amt):
                order.append("self"); acc.detach(self)

        s2 = Spy()
        a.attach(SelfDetach()); a.attach(s2)
        a.deposit(5)
        self.assertEqual(order, ["self"]); self.assertEqual(s2.calls, [5])

    def test_detach_other_during_notify(self):
        a, s2 = Account(), Spy()

        class Killer(IObserver):
            def update(self, acc, amt):
                acc.detach(s2)

        a.attach(Killer()); a.attach(s2); a.deposit(5)
        self.assertEqual(s2.calls, [])


class TestCustomers(unittest.TestCase):
    def test_full(self):
        _, acc, atm, _ = build(FullWithdrawalCustomer)
        atm.handleLogin("ACC1"); acc.deposit(500)
        self.assertEqual(acc.getBalance(), 0)

    def test_reserve(self):
        _, acc, atm, _ = build(ReserveCustomer, reserve=100)
        atm.handleLogin("ACC1"); acc.deposit(250)
        self.assertEqual(acc.getBalance(), 100)
        acc.deposit(30)  # 130 -> знімає 30
        self.assertEqual(acc.getBalance(), 100)

    def test_reserve_not_reached(self):
        _, acc, atm, _ = build(ReserveCustomer, reserve=100)
        atm.handleLogin("ACC1"); acc.deposit(50)
        self.assertEqual(acc.getBalance(), 50)

    def test_percent(self):
        _, acc, atm, _ = build(PercentCustomer, percent=50)
        atm.handleLogin("ACC1"); acc.deposit(200)
        self.assertEqual(acc.getBalance(), 100)

    def test_no_subscription_without_login(self):
        _, acc, atm, _ = build(FullWithdrawalCustomer)
        acc.deposit(100)
        self.assertEqual(acc.getBalance(), 100)

    def test_logout_unsubscribes(self):
        _, acc, atm, _ = build(FullWithdrawalCustomer)
        atm.handleLogin("ACC1"); atm.handleLogout(); acc.deposit(100)
        self.assertEqual(acc.getBalance(), 100)

    def test_relogin_no_duplicates(self):
        _, acc, atm, c = build(FullWithdrawalCustomer)
        atm.handleLogin("ACC1"); atm.handleLogin("ACC1")
        self.assertEqual(len(acc._observers), 1)

    def test_abstract_and_final(self):
        with self.assertRaises(TypeError):
            Customer("x", "1", "A", None)


if __name__ == "__main__":
    unittest.main()
