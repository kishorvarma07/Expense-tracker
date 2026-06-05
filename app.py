from io import BytesIO
from pathlib import Path
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

from database import FinanceDatabase
from transactions import TransactionManager
from reports import ReportGenerator
from charts import ChartBuilder

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "finance_data.csv"

app = Flask(__name__)
app.secret_key = "replace_this_with_a_secure_value"

budget_goal = 2500.0

finance_db = FinanceDatabase(csv_path=str(DATA_PATH))
transaction_manager = TransactionManager(finance_db)
report_generator = ReportGenerator(finance_db)


def refresh_data():
    finance_db.data = finance_db.load_data()


def get_year_options():
    years = finance_db.get_all_transactions()["date"].dt.year.dropna().astype(int).unique().tolist()
    years = sorted([int(year) for year in years if year > 0], reverse=True)
    if datetime.now().year not in years:
        years.insert(0, datetime.now().year)
    return [str(year) for year in years]


@app.route("/")
def dashboard():
    summary = report_generator.get_summary()
    progress = int(min(100, (summary["savings"] / budget_goal * 100) if budget_goal > 0 else 0))
    return render_template(
        "dashboard.html",
        title="Dashboard",
        summary=summary,
        progress=progress,
        budget_goal=budget_goal,
        categories=finance_db.get_categories(),
    )


@app.route("/add/<string:tx_type>", methods=["GET", "POST"])
def add_transaction(tx_type):
    tx_type = tx_type.capitalize()
    if tx_type not in ["Income", "Expense"]:
        flash("Invalid transaction type.", "danger")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        date_text = request.form.get("date")
        category = request.form.get("category")
        amount = request.form.get("amount")
        description = request.form.get("description")

        try:
            if tx_type == "Income":
                transaction_manager.add_income(date_text, category, amount, description)
            else:
                transaction_manager.add_expense(date_text, category, amount, description)
            refresh_data()
            flash(f"{tx_type} saved successfully.", "success")
            return redirect(url_for("dashboard"))
        except Exception as exc:
            flash(str(exc), "danger")

    return render_template(
        "form.html",
        title=f"Add {tx_type}",
        tx_type=tx_type,
        categories=finance_db.get_categories(),
        today=datetime.now().strftime("%Y-%m-%d"),
    )


@app.route("/history")
def history():
    search_text = request.args.get("search", "")
    tx_type = request.args.get("type", "")
    category = request.args.get("category", "")
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")
    sort_by = request.args.get("sort_by", "date")
    order = request.args.get("order", "desc")

    try:
        transactions = transaction_manager.search_transactions(search_text, start_date, end_date, tx_type or None, category or None)
        ascending = order == "asc"
        if sort_by in ["id", "date", "type", "category", "amount"]:
            transactions = transactions.sort_values(by=sort_by, ascending=ascending)
        transaction_list = [
            {
                "id": int(row["id"]),
                "date": row["date"].strftime("%Y-%m-%d") if not row["date"].isna() else "",
                "type": row["type"],
                "category": row["category"],
                "amount": f"{row['amount']:.2f}",
                "description": row["description"],
            }
            for _, row in transactions.iterrows()
        ]
    except Exception as exc:
        flash(str(exc), "danger")
        transaction_list = []

    return render_template(
        "history.html",
        title="Transaction History",
        transactions=transaction_list,
        categories=finance_db.get_categories(),
        search_text=search_text,
        selected_type=tx_type,
        selected_category=category,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        order=order,
    )


@app.route("/edit/<int:tx_id>", methods=["GET", "POST"])
def edit_transaction(tx_id):
    try:
        transaction = transaction_manager.get_transaction(tx_id)
    except Exception as exc:
        flash(str(exc), "danger")
        return redirect(url_for("history"))

    if request.method == "POST":
        date_text = request.form.get("date")
        tx_type = request.form.get("type")
        category = request.form.get("category")
        amount = request.form.get("amount")
        description = request.form.get("description")

        try:
            transaction_manager.edit_transaction(tx_id, date_text, tx_type, category, amount, description)
            refresh_data()
            flash("Transaction updated successfully.", "success")
            return redirect(url_for("history"))
        except Exception as exc:
            flash(str(exc), "danger")
            transaction.update({"date": date_text, "type": tx_type, "category": category, "amount": amount, "description": description})

    return render_template(
        "edit_transaction.html",
        title="Edit Transaction",
        transaction=transaction,
        categories=finance_db.get_categories(),
    )


@app.route("/delete/<int:tx_id>", methods=["POST"])
def delete_transaction(tx_id):
    try:
        finance_db.delete_transaction(tx_id)
        refresh_data()
        flash("Transaction deleted successfully.", "success")
    except Exception as exc:
        flash(str(exc), "danger")
    return redirect(url_for("history"))


@app.route("/reports")
def reports():
    year = request.args.get("year", str(datetime.now().year))
    month = request.args.get("month", "All")
    try:
        year_int = int(year)
        month_int = None if month == "All" else int(month)
        report_data = report_generator.yearly_report(year_int) if month_int is None else report_generator.monthly_report(year_int, month_int)
        category_report = report_data["category_report"].to_dict("records")
    except Exception:
        flash("Unable to generate report for selected period.", "danger")
        report_data = report_generator.get_summary()
        category_report = []

    return render_template(
        "reports.html",
        title="Reports",
        report_data=report_data,
        category_report=category_report,
        years=get_year_options(),
        selected_year=year,
        selected_month=month,
    )


@app.route("/export/report/<string:export_format>")
def export_report(export_format):
    year = request.args.get("year", str(datetime.now().year))
    month = request.args.get("month", "All")
    year_int = int(year)
    month_int = None if month == "All" else int(month)
    report_df = report_generator.category_expense_report(year=year_int, month=month_int)

    if export_format == "csv":
        output = BytesIO()
        report_df.to_csv(output, index=False)
        output.seek(0)
        return send_file(output, download_name=f"expense_report_{year}_{month}.csv", as_attachment=True, mimetype="text/csv")
    elif export_format == "xlsx":
        output = BytesIO()
        report_df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)
        return send_file(output, download_name=f"expense_report_{year}_{month}.xlsx", as_attachment=True, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    else:
        flash("Unsupported export format.", "danger")
        return redirect(url_for("reports"))


@app.route("/charts")
def charts():
    return render_template("charts.html", title="Charts")


@app.route("/chart/<string:chart_name>.png")
def chart_image(chart_name):
    chart_data = finance_db.get_all_transactions()
    if chart_name == "income_expense":
        figure = ChartBuilder.income_vs_expense_bar(chart_data)
    elif chart_name == "expense_distribution":
        figure = ChartBuilder.expense_distribution_pie(chart_data)
    elif chart_name == "monthly_spending":
        figure = ChartBuilder.monthly_spending_line(chart_data)
    elif chart_name == "savings_trend":
        figure = ChartBuilder.savings_trend(chart_data)
    else:
        flash("Unknown chart.", "danger")
        return redirect(url_for("charts"))

    canvas = FigureCanvas(figure)
    output = BytesIO()
    canvas.print_png(output)
    output.seek(0)
    return send_file(output, mimetype="image/png")


@app.route("/settings", methods=["GET", "POST"])
def settings():
    global budget_goal
    if request.method == "POST":
        value = request.form.get("budget_goal", "")
        try:
            budget_goal = float(value)
            if budget_goal <= 0:
                raise ValueError
            flash("Budget goal updated successfully.", "success")
        except ValueError:
            flash("Budget goal must be a positive number.", "danger")
    return render_template(
        "settings.html",
        title="Settings",
        budget_goal=budget_goal,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
