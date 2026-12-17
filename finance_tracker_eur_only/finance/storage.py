

import csv
import os
import tempfile
from .paths import DATA_DIR

from .exceptions import StorageError, ValidationError
from .transaction import Transaction

HEADER = ["date", "description", "amount", "kind", "category"]


class TransactionStore:
   

    def __init__(self, path=None) -> None:
        self.path = DATA_DIR / "transactions.csv" if path is None else path
        self.skipped = 0  # Rows that were damaged during the last load.

    def load(self) -> list:
        """Return all valid transactions; damaged rows are counted."""
        transactions = []
        self.skipped = 0
        try:
            with open(self.path, "r", newline="", encoding="utf-8") as file:
                reader = csv.reader(file, strict=True)
                is_header = True
                for row in reader:
                    if is_header:
                        is_header = False
                        if row != HEADER:
                            raise StorageError("Unrecognised CSV format. Back up older multi-currency data and use a new data file.")
                        continue
                    if not row:
                        continue
                    try:
                        transactions.append(Transaction.from_row(row))
                    except ValidationError:
                        self.skipped += 1
        except FileNotFoundError:
            return []  # First start: there is no data yet.
        except (OSError, UnicodeError, csv.Error) as error:
            raise StorageError(f"Cannot read {self.path}: {error}")
        return transactions

    def save(self, transactions: list) -> None:
        
        folder = os.path.dirname(self.path)
        try:
            if folder != "":
                os.makedirs(folder, exist_ok=True)
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8",
                                                 dir=folder or ".", delete=False) as file:
                    temporary = file.name
                    writer = csv.writer(file)
                    writer.writerow(HEADER)
                    for transaction in transactions:
                        writer.writerow(transaction.to_row())
                os.replace(temporary, self.path)
            finally:
                if temporary and os.path.exists(temporary):
                    os.unlink(temporary)
        except OSError as error:
            raise StorageError(f"Cannot save {self.path}: {error}")


def write_text_file(path: str, text: str) -> None:
    
    folder = os.path.dirname(path)
    try:
        if folder != "":
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
            file.write("\n")
    except OSError as error:
        raise StorageError(f"Cannot write {path}: {error}")
