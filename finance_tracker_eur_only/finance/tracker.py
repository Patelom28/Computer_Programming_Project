

from decimal import Decimal
from .exceptions import ValidationError
from .transaction import Transaction


class FinanceTracker:
   

    def __init__(self, store, categoriser) -> None:
        self.store = store
        self.categoriser = categoriser
        self.transactions = self.store.load()

    # ----- changing the data -----

    def add(self, date, description, amount, kind,
            category: str = "") -> Transaction:
        
        category_text = str(category).strip()
        if category_text == "" or category_text.lower() == "auto":
            category_text = self.categoriser.suggest(str(description))
        transaction = Transaction(date, description, amount, kind, category_text)
        if self.store.skipped:
            raise ValidationError("Repair damaged CSV rows before editing transactions.")
        updated = self.transactions + [transaction]
        self.store.save(updated)
        self.transactions = updated
        return transaction

    def delete(self, index: int) -> Transaction:
        """Remove and return the transaction at the given position."""
        if index < 0 or index >= len(self.transactions):
            raise ValidationError("Select a transaction first.")
        if self.store.skipped:
            raise ValidationError("Repair damaged CSV rows before editing transactions.")
        updated = self.transactions[:]
        removed = updated.pop(index)
        self.store.save(updated)
        self.transactions = updated
        return removed

    # ----- calculations in EUR -----

    def totals(self) -> tuple:
        """Return (income, expenses, balance)."""
        income = Decimal("0")
        expenses = Decimal("0")
        for transaction in self.transactions:
            amount = transaction.amount
            if transaction.kind == "income":
                income += amount
            else:
                expenses += amount
        return income, expenses, income - expenses

    def expenses_by_category(self) -> dict:
        """Return a dictionary {category: total expenses}."""
        result = {}
        for transaction in self.transactions:
            if transaction.kind != "expense":
                continue
            category = transaction.category
            if category not in result:
                result[category] = Decimal("0")
            result[category] += transaction.amount
        return result

    def monthly_totals(self) -> dict:
        """Return a dictionary {"2026-12": [income, expenses]}."""
        result = {}
        for transaction in self.transactions:
            month = transaction.date[:7]
            if month not in result:
                result[month] = [Decimal("0"), Decimal("0")]
            amount = transaction.amount
            if transaction.kind == "income":
                result[month][0] += amount
            else:
                result[month][1] += amount
        return result
