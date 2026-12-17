
from decimal import Decimal

BAR_WIDTH = 30


class ReportBuilder:


    def __init__(self, tracker) -> None:
        self.tracker = tracker
        self.currency = "EUR"

    @staticmethod
    def bar(value: float, maximum: float, width: int = BAR_WIDTH) -> str:
        
        if maximum <= 0 or value <= 0:
            return ""
        length = int(width * value / maximum)
        if length == 0:
            length = 1  # Even a small value gets a visible bar.
        return "#" * length

    def summary_text(self) -> str:
        
        income, expenses, balance = self.tracker.totals()
        count = len(self.tracker.transactions)
        return (f"Summary ({count} transactions, {self.currency})\n"
                f"  Income   {income:>12,.2f}\n"
                f"  Expenses {expenses:>12,.2f}\n"
                f"  Balance  {balance:>12,.2f}")

    def category_text(self) -> str:
        
        by_category = self.tracker.expenses_by_category()
        lines = [f"Spending by category ({self.currency})"]
        if not by_category:
            lines.append("  (no expenses yet)")
            return "\n".join(lines)
        rows = []
        total = Decimal("0")
        for category in by_category:
            amount = by_category[category]
            rows.append((amount, category))
            total += amount
        rows.sort()
        rows.reverse()
        biggest = rows[0][0]
        for amount, category in rows:
            share = amount / total if total else Decimal("0")
            bar = ReportBuilder.bar(amount, biggest)
            lines.append(f"  {category:<14}{amount:>10,.2f} "
                         f"{share:>6.1%}  {bar}")
        return "\n".join(lines)

    def monthly_text(self) -> str:
        """Return income and expenses per month with a trend note."""
        monthly = self.tracker.monthly_totals()
        lines = [f"Monthly trend ({self.currency})"]
        if not monthly:
            lines.append("  (no transactions yet)")
            return "\n".join(lines)
        months = list(monthly.keys())
        months.sort()
        biggest = 0.0
        for month in months:
            biggest = max(biggest, monthly[month][0], monthly[month][1])
        previous = None
        for month in months:
            income, expenses = monthly[month]
            if previous is None:
                trend = ""
            elif expenses > previous:
                trend = "  (expenses up)"
            elif expenses < previous:
                trend = "  (expenses down)"
            else:
                trend = "  (expenses unchanged)"
            previous = expenses
            lines.append(f"  {month}  net {income - expenses:>10,.2f}"
                         f"{trend}")
            lines.append(f"    in  {income:>10,.2f} "
                         f"{ReportBuilder.bar(income, biggest)}")
            lines.append(f"    out {expenses:>10,.2f} "
                         f"{ReportBuilder.bar(expenses, biggest)}")
        return "\n".join(lines)

    def build(self) -> str:
        """Return the complete report."""
        parts = [self.summary_text(), self.category_text(),
                 self.monthly_text()]
        return "\n\n".join(parts)
