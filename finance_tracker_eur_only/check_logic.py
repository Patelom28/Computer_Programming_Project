
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from finance.categoriser import Categoriser
from finance.exceptions import ValidationError, StorageError
from finance.report import ReportBuilder
from finance.storage import TransactionStore, write_text_file
from finance.tracker import FinanceTracker
from finance.transaction import Transaction


class FinanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'transactions.csv'
        self.store = TransactionStore(self.path)
        self.tracker = FinanceTracker(self.store, Categoriser())

    def add(self, description='Rent', amount='10', kind='expense', date='2026-12-01', category='auto'):
        return self.tracker.add(date, description, amount, kind, category)

    def test_empty(self):
        self.assertEqual(self.tracker.totals(), (0, 0, 0))

    def test_totals(self):
        self.add('Salary', '2000', 'income')
        self.add('Rent', '650')
        self.add('REWE', '80')
        self.add('Train ticket', '30')
        self.assertEqual(self.tracker.totals(), (2000, 760, 1240))

    def test_precision(self):
        self.add(amount='0.10')
        self.add(amount='0.20')
        self.assertEqual(self.tracker.totals()[1], Decimal('0.30'))

    def test_validation(self):
        for amount in ('-1', '0', 'abc', 'NaN', '1.234'):
            with self.subTest(amount=amount), self.assertRaises(ValidationError):
                self.add(amount=amount)
        self.assertEqual(len(self.tracker.transactions), 0)

    def test_invalid_date(self):
        with self.assertRaises(ValidationError):
            self.add(date='2026-02-30')

    def test_categories(self):
        self.assertEqual(self.add('REWE').category, 'groceries')
        self.assertEqual(self.add('Train ticket').category, 'transport')
        self.assertEqual(self.add('different').category, 'other')
        self.assertEqual(self.add('Rent', category='custom').category, 'custom')
        self.assertEqual(self.tracker.expenses_by_category()['groceries'], 10)

    def test_persistence(self):
        self.add('Rent, December')
        loaded = FinanceTracker(TransactionStore(self.path), Categoriser())
        self.assertEqual(loaded.transactions[0].description, 'Rent, December')
        self.assertEqual(loaded.totals(), self.tracker.totals())

    def test_delete(self):
        self.add()
        self.tracker.delete(0)
        self.assertEqual(self.store.load(), [])
        with self.assertRaises(ValidationError):
            self.tracker.delete(0)

    def test_report(self):
        self.add(amount='10', date='2026-11-01')
        self.add(amount='20')
        text = ReportBuilder(self.tracker).build()
        self.assertIn('expenses up', text)
        self.assertIn('#', text)
        self.assertIn('EUR', text)
        path = self.path.parent / 'report.txt'
        write_text_file(path, text)
        self.assertEqual(path.read_text().strip(), text.strip())

    def test_damaged_rows(self):
        self.path.write_text('date,description,amount,kind,category\ninvalid,row\n')
        tracker = FinanceTracker(self.store, Categoriser())
        self.assertEqual(self.store.skipped, 1)
        with self.assertRaises(ValidationError):
            tracker.add('2026-12-01', 'Rent', '10', 'expense')
        self.assertIn('invalid,row', self.path.read_text())

    def test_old_schema_rejected(self):
        self.path.write_text('date,description,amount,currency,kind,category\n')
        with self.assertRaises(StorageError):
            self.store.load()

    def test_save_failure(self):
        self.store.path = self.path.parent
        with self.assertRaises(StorageError):
            self.add()
        self.assertEqual(self.tracker.transactions, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
