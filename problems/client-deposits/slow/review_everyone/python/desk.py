from account import Account
from calls import Calls
from contract import Contract
from journal import Journal
from product import Product


class MarginDesk:
    """Knows what clients have, what they need, and who is short of money."""

    def __init__(self, extra: int) -> None:
        self._products: dict[str, Product] = {}
        self._contracts: dict[str, Contract] = {}
        self._accounts: dict[str, Account] = {}
        self._journal = Journal()
        self._calls = Calls(extra, self._journal)

    def addProduct(self, product: str, rate: int, spread: int) -> bool:
        if product in self._products:
            return False
        self._products[product] = Product(rate, spread)
        return True

    def addContract(self, contract: str, product: str, price: int) -> bool:
        if contract in self._contracts or product not in self._products:
            return False
        self._contracts[contract] = Contract(self._products[product], price)
        return True

    def addClient(self, client: str) -> bool:
        if client in self._accounts:
            return False
        self._accounts[client] = Account(client, len(self._accounts))
        return True

    def deposit(self, client: str, amount: int) -> bool:
        account = self._accounts.get(client)
        if account is None:
            return False
        account.pay(amount)
        self._calls.review([account])
        return True

    def withdraw(self, client: str, amount: int) -> bool:
        account = self._accounts.get(client)
        if account is None or account.worth - amount < self._calls.target(account):
            return False
        account.pay(-amount)
        return True

    def trade(self, client: str, contract: str, lots: int, price: int) -> bool:
        account, traded = self._accounts.get(client), self._live(contract)
        if account is None or traded is None:
            return False
        account.trade(traded, lots, price)
        self._calls.review([account])
        return True

    def price(self, contract: str, price: int) -> bool:
        found = self._live(contract)
        if found is None:
            return False
        found.move_to(price)
        self._calls.review(self._accounts.values())
        return True

    def expire(self, contract: str, price: int) -> bool:
        found = self._live(contract)
        if found is None:
            return False
        found.move_to(price)
        holders = list(found.holders.items())
        for account, lots in holders:
            account.trade(found, -lots, price)
        found.expired = True
        self._calls.review(account for account, _ in holders)
        return True

    def status(self, client: str) -> list[int]:
        account = self._accounts.get(client)
        if account is None:
            return [0, 0, 0]
        return [account.worth, account.need, self._calls.amount(account)]

    def openCalls(self, count: int) -> list[str]:
        return self._calls.first(count)

    def journal(self, since: int) -> list[str]:
        return self._journal.since(since)

    def _live(self, contract: str) -> Contract | None:
        """The contract, if it is known and can still be traded."""
        found = self._contracts.get(contract)
        return None if found is None or found.expired else found
