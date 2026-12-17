

import datetime
import re
from decimal import Decimal, ROUND_HALF_UP

from .exceptions import ValidationError

DATE_PATTERN = re.compile(
    r"^(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})$"
)
AMOUNT_PATTERN = re.compile(r"^\d+(\.\d{1,2})?$")
MAX_TEXT_LENGTH = 60
MAX_AMOUNT = 1000000000


class Transaction:
    

    KINDS = ("income", "expense")

    def __init__(self, date: str, description: str, amount,
                 kind: str, category: str) -> None:
        self.date = date
        self.description = description
        self.amount = amount
        self.kind = kind
        self.category = category

    # ----- validation helpers (static: they need no object) -----

    @staticmethod
    def clean_date(value) -> str:
        
        text = str(value).strip()
        match = DATE_PATTERN.match(text)
        if match is None:
            raise ValidationError("Date must look like 2026-12-31.")
        try:
            datetime.date(int(match.group("year")),
                          int(match.group("month")),
                          int(match.group("day")))
        except ValueError:
            raise ValidationError(f"{text} is not a real calendar date.")
        return text

    @staticmethod
    def clean_amount(value) -> Decimal:
        
        if isinstance(value, str):
            text = value.strip().replace(",", ".")
            if AMOUNT_PATTERN.match(text) is None:
                raise ValidationError(
                    "Amount must be a positive number such as 12.50."
                )
            number = Decimal(text)
        elif isinstance(value, (int, float, Decimal)) and not isinstance(value, bool):
            number = Decimal(str(value))
        else:
            raise ValidationError("Amount must be a number.")
        if not number.is_finite() or number <= 0:
            raise ValidationError("Amount must be greater than zero.")
        if number > MAX_AMOUNT:
            raise ValidationError("Amount is too large.")
        number = number.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if number == 0:
            raise ValidationError("Amount must be at least one cent.")
        return number

    @staticmethod
    def clean_text(value, field_name: str) -> str:
        """Return a trimmed, non-empty text of limited length."""
        text = str(value).strip()
        if text == "":
            raise ValidationError(f"{field_name} must not be empty.")
        if len(text) > MAX_TEXT_LENGTH:
            raise ValidationError(
                f"{field_name} must have at most {MAX_TEXT_LENGTH} letters."
            )
        return text

    # ----- properties -----

    @property
    def date(self) -> str:
        return self._date

    @date.setter
    def date(self, value) -> None:
        self._date = Transaction.clean_date(value)

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value) -> None:
        self._description = Transaction.clean_text(value, "Description")

    @property
    def amount(self) -> Decimal:
        return self._amount

    @amount.setter
    def amount(self, value) -> None:
        self._amount = Transaction.clean_amount(value)

    @property
    def kind(self) -> str:
        return self._kind

    @kind.setter
    def kind(self, value) -> None:
        text = str(value).strip().lower()
        if text not in Transaction.KINDS:
            raise ValidationError("Type must be income or expense.")
        self._kind = text

    @property
    def category(self) -> str:
        return self._category

    @category.setter
    def category(self, value) -> None:
        self._category = Transaction.clean_text(value, "Category").lower()

    # ----- conversion to and from CSV rows -----

    def to_row(self) -> list:
        return [self.date, self.description, f"{self.amount:.2f}",
                self.kind, self.category]

    @classmethod
    def from_row(cls, row: list) -> "Transaction":
        if len(row) != 5:
            raise ValidationError("A row must have 5 fields.")
        return cls(*row)

    def __str__(self) -> str:
        sign = "+" if self.kind == "income" else "-"
        return (f"{self.date}  {sign}{self.amount:>10,.2f} EUR"
                f"  {self.category:<14}{self.description}")
