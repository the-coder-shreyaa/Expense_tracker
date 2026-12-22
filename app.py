import csv
import sqlite3
import tkinter as tk
from datetime import date, datetime
from tkinter import filedialog, messagebox, ttk

DB_NAME = "expenses.db"
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education", "Health", "Entertainment", "Other"]


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("940x620")
        self.root.minsize(800, 540)
        self.connection = sqlite3.connect(DB_NAME)
        self.create_table()
        self.setup_style()
        self.build_window()
        self.load_expenses()
        self.update_summary()

    def create_table(self):
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_date TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                note TEXT
            )
        """)
        self.connection.commit()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 9), padding=(10, 6))
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=27)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("Header.TLabel", font=("Segoe UI", 19, "bold"), foreground="#18324b")
        style.configure("Small.TLabel", font=("Segoe UI", 9), foreground="#5d6b78")

    def build_window(self):
        self.root.configure(bg="#f3f6f8")
        main = ttk.Frame(self.root, padding=18)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Expense Tracker", style="Header.TLabel").pack(anchor="w")
        ttk.Label(main, text="Record daily spending and keep an eye on your monthly budget.", style="Small.TLabel").pack(anchor="w", pady=(2, 14))

        summary = ttk.Frame(main)
        summary.pack(fill="x", pady=(0, 14))
        self.total_label = self.summary_card(summary, "TOTAL SPENDING", "₹0.00")
        self.month_label = self.summary_card(summary, "THIS MONTH", "₹0.00")
        self.count_label = self.summary_card(summary, "RECORDED EXPENSES", "0")

        content = ttk.Frame(main)
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        form = ttk.LabelFrame(content, text="  Add an expense  ", padding=14)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Expense name").grid(row=0, column=0, sticky="w", pady=6)
        self.title_entry = ttk.Entry(form)
        self.title_entry.grid(row=0, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Amount (₹)").grid(row=1, column=0, sticky="w", pady=6)
        self.amount_entry = ttk.Entry(form)
        self.amount_entry.grid(row=1, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Category").grid(row=2, column=0, sticky="w", pady=6)
        self.category_box = ttk.Combobox(form, values=CATEGORIES, state="readonly")
        self.category_box.set("Food")
        self.category_box.grid(row=2, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Date (YYYY-MM-DD)").grid(row=3, column=0, sticky="w", pady=6)
        self.date_entry = ttk.Entry(form)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=3, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Note (optional)").grid(row=4, column=0, sticky="nw", pady=6)
        self.note_entry = tk.Text(form, height=3, width=20, font=("Segoe UI", 9), wrap="word")
        self.note_entry.grid(row=4, column=1, sticky="ew", pady=6)

        ttk.Button(form, text="Save expense", command=self.add_expense).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(12, 6))
        ttk.Button(form, text="Clear form", command=self.clear_form).grid(row=6, column=0, columnspan=2, sticky="ew")
        ttk.Label(form, text="Your entries are saved on this computer.", style="Small.TLabel", wraplength=250).grid(row=7, column=0, columnspan=2, sticky="w", pady=(16, 0))

        records = ttk.LabelFrame(content, text="  Expense records  ", padding=12)
        records.grid(row=0, column=1, sticky="nsew")
        records.columnconfigure(0, weight=1)
        records.rowconfigure(1, weight=1)

        filter_row = ttk.Frame(records)
        filter_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(filter_row, text="Month:").pack(side="left")
        self.month_filter = ttk.Entry(filter_row, width=10)
        self.month_filter.insert(0, date.today().strftime("%Y-%m"))
        self.month_filter.pack(side="left", padx=(5, 10))
        ttk.Button(filter_row, text="Filter", command=self.load_expenses).pack(side="left")
        ttk.Button(filter_row, text="Show all", command=self.show_all).pack(side="left", padx=5)

        table_frame = ttk.Frame(records)
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        columns = ("date", "title", "category", "amount")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        headings = {"date": "Date", "title": "Expense", "category": "Category", "amount": "Amount (₹)"}
        widths = {"date": 92, "title": 150, "category": 105, "amount": 95}
        for col in columns:
            self.table.heading(col, text=headings[col])
            self.table.column(col, width=widths[col], anchor="w" if col != "amount" else "e")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        actions = ttk.Frame(records)
        actions.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        ttk.Button(actions, text="Delete selected", command=self.delete_expense).pack(side="left")
        ttk.Button(actions, text="Export CSV", command=self.export_csv).pack(side="left", padx=6)
        ttk.Button(actions, text="Monthly report", command=self.monthly_report).pack(side="right")

    def summary_card(self, parent, heading, value):
        card = ttk.LabelFrame(parent, text=f"  {heading}  ", padding=(12, 8))
        card.pack(side="left", fill="x", expand=True, padx=(0, 10))
        label = ttk.Label(card, text=value, font=("Segoe UI", 16, "bold"), foreground="#18324b")
        label.pack(anchor="w")
        return label

    def add_expense(self):
        title = self.title_entry.get().strip()
        amount_text = self.amount_entry.get().strip()
        category = self.category_box.get().strip()
        expense_date = self.date_entry.get().strip()
        note = self.note_entry.get("1.0", "end").strip()

        if not title or not amount_text or not expense_date:
            messagebox.showwarning("Missing details", "Please enter the expense name, amount and date.")
            return
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid amount", "Enter an amount greater than zero.")
            return
        try:
            datetime.strptime(expense_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid date", "Use the date format YYYY-MM-DD.")
            return

        self.connection.execute(
            "INSERT INTO expenses (expense_date, title, category, amount, note) VALUES (?, ?, ?, ?, ?)",
            (expense_date, title, category, amount, note)
        )
        self.connection.commit()
        self.clear_form()
        self.load_expenses()
        self.update_summary()
        messagebox.showinfo("Saved", "Expense added successfully.")

    def clear_form(self):
        self.title_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")
        self.category_box.set("Food")
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, date.today().isoformat())
        self.note_entry.delete("1.0", "end")

    def load_expenses(self):
        for item in self.table.get_children():
            self.table.delete(item)
        month = self.month_filter.get().strip()
        if month:
            if len(month) != 7 or month[4] != "-":
                messagebox.showwarning("Invalid month", "Enter the month as YYYY-MM, or use Show all.")
                return
            rows = self.connection.execute(
                "SELECT id, expense_date, title, category, amount FROM expenses WHERE substr(expense_date, 1, 7) = ? ORDER BY expense_date DESC, id DESC",
                (month,)
            ).fetchall()
        else:
            rows = self.connection.execute(
                "SELECT id, expense_date, title, category, amount FROM expenses ORDER BY expense_date DESC, id DESC"
            ).fetchall()
        for row in rows:
            self.table.insert("", "end", iid=str(row[0]), values=(row[1], row[2], row[3], f"{row[4]:.2f}"))

    def show_all(self):
        self.month_filter.delete(0, "end")
        self.load_expenses()

    def delete_expense(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Select a record", "Choose an expense to delete first.")
            return
        if messagebox.askyesno("Confirm delete", "Delete the selected expense?"):
            self.connection.execute("DELETE FROM expenses WHERE id = ?", (int(selected[0]),))
            self.connection.commit()
            self.load_expenses()
            self.update_summary()

    def update_summary(self):
        total = self.connection.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses").fetchone()[0]
        month = date.today().strftime("%Y-%m")
        monthly = self.connection.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE substr(expense_date, 1, 7) = ?", (month,)
        ).fetchone()[0]
        count = self.connection.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        self.total_label.config(text=f"₹{total:,.2f}")
        self.month_label.config(text=f"₹{monthly:,.2f}")
        self.count_label.config(text=str(count))

    def monthly_report(self):
        month = self.month_filter.get().strip()
        if not month:
            month = date.today().strftime("%Y-%m")
        if len(month) != 7 or month[4] != "-":
            messagebox.showwarning("Invalid month", "Enter the month as YYYY-MM.")
            return
        rows = self.connection.execute(
            "SELECT category, SUM(amount), COUNT(*) FROM expenses WHERE substr(expense_date, 1, 7) = ? GROUP BY category ORDER BY SUM(amount) DESC",
            (month,)
        ).fetchall()
        total = sum(row[1] for row in rows)
        report = [f"Monthly Expense Report - {month}", "=" * 38, "Category                 Amount       Entries", "-" * 48]
        for category, amount, count in rows:
            report.append(f"{category:<22} ₹{amount:>10.2f}   {count:>5}")
        report.extend(["-" * 48, f"Total spending: ₹{total:.2f}"])
        if not rows:
            report.append("No expenses recorded for this month.")
        messagebox.showinfo("Monthly report", "\n".join(report))

    def export_csv(self):
        rows = self.connection.execute(
            "SELECT expense_date, title, category, amount, note FROM expenses ORDER BY expense_date DESC, id DESC"
        ).fetchall()
        if not rows:
            messagebox.showinfo("No records", "There are no expenses to export yet.")
            return
        path = filedialog.asksaveasfilename(
            title="Save expense records", defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")], initialfile="expense_records.csv"
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Date", "Expense", "Category", "Amount", "Note"])
            writer.writerows(rows)
        messagebox.showinfo("Export complete", f"Records exported to:\n{path}")

    def close(self):
        self.connection.close()
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = ExpenseTracker(window)
    window.protocol("WM_DELETE_WINDOW", app.close)
    window.mainloop()
