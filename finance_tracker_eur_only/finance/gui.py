

import datetime
from .paths import DATA_DIR
import tkinter as tk
from tkinter import ttk

from .exceptions import TrackerError
from .report import ReportBuilder
from .storage import write_text_file
from .transaction import Transaction

REPORT_PATH = DATA_DIR / "report.txt"


class FinanceApp:
    

    def __init__(self, root, tracker) -> None:
        self.root = root
        self.tracker = tracker
        self.report_text = ""
        self.root.title("Personal Finance Tracker")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(root, highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(root, orient="vertical", command=self.canvas.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(root, orient="horizontal", command=self.canvas.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        self.canvas.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.panel = ttk.Frame(self.canvas)
        window = self.canvas.create_window(0, 0, anchor="nw", window=self.panel)
        self.panel.bind("<Configure>", lambda event: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda event: self.canvas.itemconfigure(window, width=max(event.width, self.panel.winfo_reqwidth()), height=max(event.height, self.panel.winfo_reqheight())))
        for column in range(5):
            self.panel.columnconfigure(column, weight=1)
        self.panel.rowconfigure(5, weight=1)
        self.panel.rowconfigure(7, weight=2)
        self.build_form()
        self.build_output()
        self.refresh_view()
        self.root.update_idletasks()
        self.root.geometry(f"{min(self.panel.winfo_reqwidth()+24, int(root.winfo_screenwidth()*0.9))}x{min(self.panel.winfo_reqheight()+24, int(root.winfo_screenheight()*0.85))}")
        if self.tracker.store.skipped:
            self.show_error("Damaged CSV rows found; repair the file before editing.")

    # ----- building the window -----

    def build_form(self) -> None:
        
        labels = ["Date (YYYY-MM-DD)", "Description", "Amount (EUR)",
                  "Type", "Category"]
        for column, text in enumerate(labels):
            tk.Label(self.panel, text=text).grid(row=0, column=column,
                                                padx=4, pady=2, sticky="w")

        self.date_entry = tk.Entry(self.panel, width=12)
        self.date_entry.insert(0, datetime.date.today().isoformat())
        self.date_entry.grid(row=1, column=0, padx=4)

        self.description_entry = tk.Entry(self.panel, width=20)
        self.description_entry.grid(row=1, column=1, padx=4)

        self.amount_entry = tk.Entry(self.panel, width=10)
        self.amount_entry.grid(row=1, column=2, padx=4)

        self.kind_box = ttk.Combobox(self.panel, width=9, state="readonly",
                                     values=list(Transaction.KINDS))
        self.kind_box.set("expense")
        self.kind_box.grid(row=1, column=3, padx=4)

        names = ["auto"] + self.tracker.categoriser.categories()
        self.category_box = ttk.Combobox(self.panel, width=14, values=names)
        self.category_box.set("auto")
        self.category_box.grid(row=1, column=4, padx=4)

        tk.Button(self.panel, text="Add transaction",
                  command=self.on_add).grid(row=2, column=0, pady=6)
        tk.Button(self.panel, text="Delete selected",
                  command=self.on_delete).grid(row=2, column=1, pady=6)
        tk.Button(self.panel, text="Save report",
                  command=self.on_save_report).grid(row=2, column=2, pady=6)

    def build_output(self) -> None:
        """Create the transaction list, the report and the status line."""
        tk.Label(self.panel, text="Transactions").grid(
            row=4, column=0, padx=4, sticky="w")
        list_frame = ttk.Frame(self.panel)
        list_frame.grid(row=5, column=0, columnspan=5, padx=4, sticky="nsew")
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        self.listbox = tk.Listbox(list_frame, width=55, height=7,
                                  font=("Courier", 10),
                                  exportselection=False)
        self.listbox.grid(row=0, column=0, sticky="nsew")

        list_scroll = ttk.Scrollbar(list_frame, command=self.listbox.yview)
        list_scroll.grid(row=0, column=1, sticky="ns")
        list_horizontal = ttk.Scrollbar(list_frame, orient="horizontal", command=self.listbox.xview)
        list_horizontal.grid(row=1, column=0, sticky="ew")
        self.listbox.configure(yscrollcommand=list_scroll.set, xscrollcommand=list_horizontal.set)
        self.balance_label = tk.Label(self.panel, text="",
                                      font=("Arial", 12))
        self.balance_label.grid(row=6, column=0, columnspan=5, pady=4,
                                sticky="w", padx=4)

        self.report_box = tk.Text(self.panel, width=55, height=12,
                                  font=("Courier", 10), state="disabled")
        self.report_box.grid(row=7, column=0, columnspan=4, padx=4, sticky="nsew")

        report_scroll = ttk.Scrollbar(self.panel, command=self.report_box.yview)
        report_scroll.grid(row=7, column=4, sticky="nsw")
        self.report_box.configure(yscrollcommand=report_scroll.set, wrap="word")
        self.status_label = tk.Label(self.panel, text="", anchor="w")
        self.status_label.grid(row=8, column=0, columnspan=5, padx=4,
                               pady=4, sticky="w")

    # ----- helpers -----

    def show_status(self, text: str) -> None:
       
        self.status_label.config(text=text, fg="black")

    def show_error(self, error) -> None:
        
        self.status_label.config(text=f"Error: {error}", fg="red")

    def set_report(self, text: str) -> None:
        
        self.report_text = text
        self.report_box.config(state="normal")
        self.report_box.delete("1.0", "end")
        self.report_box.insert("end", text)
        self.report_box.config(state="disabled")

    def refresh_view(self) -> None:
        
        self.listbox.delete(0, "end")
        for transaction in self.tracker.transactions:
            self.listbox.insert("end", str(transaction))
        try:
            income, expenses, balance = self.tracker.totals()
            text = ReportBuilder(self.tracker).build()
        except TrackerError as error:
            self.balance_label.config(text="Balance: not available")
            self.set_report(f"Report not available: {error}")
            return
        currency = "EUR"
        self.balance_label.config(
            text=f"Balance: {balance:,.2f} {currency}   "
                 f"(income {income:,.2f}, expenses {expenses:,.2f})")
        self.set_report(text)

    # ----- button handlers -----

    def on_add(self) -> None:
        """Add the transaction typed into the form."""
        try:
            transaction = self.tracker.add(
                self.date_entry.get(), self.description_entry.get(),
                self.amount_entry.get(),
                self.kind_box.get(), self.category_box.get())
        except TrackerError as error:
            self.show_error(error)
            return
        self.description_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")
        self.refresh_view()
        self.show_status(f"Added {transaction.kind}: "
                         f"{transaction.description} "
                         f"({transaction.category}).")

    def on_delete(self) -> None:
        """Delete the transaction selected in the list."""
        selection = self.listbox.curselection()
        if not selection:
            self.show_error("Select a transaction in the list first.")
            return
        try:
            removed = self.tracker.delete(selection[0])
        except TrackerError as error:
            self.show_error(error)
            return
        self.refresh_view()
        self.show_status(f"Deleted: {removed.description}.")

    def on_save_report(self) -> None:
        """Save the current report as a text file."""
        try:
            write_text_file(REPORT_PATH, self.report_text)
        except TrackerError as error:
            self.show_error(error)
            return
        self.show_status(f"Report saved to {REPORT_PATH}.")
