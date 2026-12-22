import csv
import io
import os
import sqlite3
from datetime import date, datetime
from flask import Flask, Response, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
DB_PATH = os.environ.get("DB_PATH", os.path.join(os.path.dirname(__file__), "expenses.db"))

CATEGORIES = [
    "Food", "Travel", "Shopping", "Bills", "Education",
    "Health", "Entertainment", "Other"
]

def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_date TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                note TEXT
            )
        """)

def valid_month(value):
    if not value:
        return True
    try:
        datetime.strptime(value, "%Y-%m")
        return len(value) == 7
    except ValueError:
        return False

@app.route("/")
def index():
    month = request.args.get("month", date.today().strftime("%Y-%m")).strip()
    if not valid_month(month):
        flash("Please select a valid month.", "error")
        month = date.today().strftime("%Y-%m")

    with get_db() as db:
        if month:
            expenses = db.execute(
                """SELECT * FROM expenses
                   WHERE substr(expense_date, 1, 7) = ?
                   ORDER BY expense_date DESC, id DESC""", (month,)
            ).fetchall()
        else:
            expenses = db.execute(
                "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC"
            ).fetchall()

        total = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses"
        ).fetchone()[0]
        current_month = date.today().strftime("%Y-%m")
        monthly_total = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE substr(expense_date, 1, 7) = ?",
            (current_month,)
        ).fetchone()[0]
        count = db.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]

    return render_template(
        "index.html", expenses=expenses, month=month, total=total,
        monthly_total=monthly_total, count=count, categories=CATEGORIES,
        today=date.today().isoformat()
    )

@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    amount_text = request.form.get("amount", "").strip()
    category = request.form.get("category", "Other").strip()
    expense_date = request.form.get("expense_date", "").strip()
    note = request.form.get("note", "").strip()

    if not title or not amount_text or not expense_date:
        flash("Please enter the expense name, amount and date.", "error")
        return redirect(url_for("index"))
    try:
        amount = float(amount_text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash("Enter a valid amount greater than zero.", "error")
        return redirect(url_for("index"))
    try:
        datetime.strptime(expense_date, "%Y-%m-%d")
    except ValueError:
        flash("Please use a valid expense date.", "error")
        return redirect(url_for("index"))
    if category not in CATEGORIES:
        category = "Other"

    with get_db() as db:
        db.execute(
            """INSERT INTO expenses (expense_date, title, category, amount, note)
               VALUES (?, ?, ?, ?, ?)""",
            (expense_date, title, category, amount, note)
        )
    flash("Expense added successfully.", "success")
    return redirect(url_for("index", month=expense_date[:7]))

@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    with get_db() as db:
        db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    flash("Expense deleted.", "success")
    return redirect(url_for("index", month=request.form.get("month", "")))

@app.route("/report")
def monthly_report():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    if not valid_month(month) or not month:
        flash("Please select a valid month.", "error")
        return redirect(url_for("index"))
    with get_db() as db:
        rows = db.execute(
            """SELECT category, SUM(amount) AS amount, COUNT(*) AS entries
               FROM expenses
               WHERE substr(expense_date, 1, 7) = ?
               GROUP BY category
               ORDER BY amount DESC""", (month,)
        ).fetchall()
    report_total = sum(row["amount"] for row in rows)
    return render_template("report.html", rows=rows, month=month, report_total=report_total)

@app.route("/export")
def export_csv():
    month = request.args.get("month", "")
    with get_db() as db:
        if month and valid_month(month):
            rows = db.execute(
                """SELECT expense_date, title, category, amount, note
                   FROM expenses WHERE substr(expense_date, 1, 7) = ?
                   ORDER BY expense_date DESC, id DESC""", (month,)
            ).fetchall()
        else:
            rows = db.execute(
                """SELECT expense_date, title, category, amount, note
                   FROM expenses ORDER BY expense_date DESC, id DESC"""
            ).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Expense", "Category", "Amount", "Note"])
    for row in rows:
        writer.writerow([row["expense_date"], row["title"], row["category"],
                         f'{row["amount"]:.2f}', row["note"] or ""])
    filename = f"expense_records_{month}.csv" if month else "expense_records.csv"
    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

init_db()

if __name__ == "__main__":
    app.run(debug=True)
