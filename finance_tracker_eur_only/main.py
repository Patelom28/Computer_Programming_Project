
import tkinter as tk

from finance.categoriser import Categoriser
from finance.exceptions import TrackerError
from finance.gui import FinanceApp
from finance.storage import TransactionStore
from finance.tracker import FinanceTracker


def build_tracker() -> FinanceTracker:
   
    store = TransactionStore()
    return FinanceTracker(store, Categoriser())


def main() -> None:
    
    try:
        tracker = build_tracker()
    except TrackerError as error:
        print(f"Cannot start the program: {error}")
        return
    root = tk.Tk()
    FinanceApp(root, tracker)
    root.mainloop()


if __name__ == "__main__":
    main()
