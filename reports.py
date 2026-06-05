import pandas as pd

class ReportGenerator:
    """Generate summaries, reports, and health metrics from the transaction database."""

    def __init__(self, database):
        self.db = database

    def get_summary(self):
        df = self.db.get_all_transactions()
        income = df.loc[df["type"] == "Income", "amount"].sum()
        expense = df.loc[df["type"] == "Expense", "amount"].sum()
        savings = income - expense
        transaction_count = len(df)
        savings_percentage = round((savings / income) * 100, 2) if income > 0 else 0.0
        health_score = self.calculate_financial_health_score(income, expense)
        return {
            "income": round(income, 2),
            "expense": round(expense, 2),
            "savings": round(savings, 2),
            "transactions": transaction_count,
            "savings_percentage": savings_percentage,
            "health_score": health_score,
        }

    def calculate_financial_health_score(self, total_income, total_expense):
        if total_income <= 0:
            return 0
        savings_ratio = max(0, (total_income - total_expense) / total_income)
        expense_ratio = min(1, total_expense / max(total_income, 1))
        score = int(round((savings_ratio * 80) + ((1 - expense_ratio) * 20)))
        return max(0, min(100, score))

    def monthly_report(self, year, month):
        df = self.db.get_all_transactions()
        mask = (df["date"].dt.year == year) & (df["date"].dt.month == month)
        month_data = df.loc[mask]
        return self._build_period_report(month_data)

    def yearly_report(self, year):
        df = self.db.get_all_transactions()
        mask = df["date"].dt.year == year
        year_data = df.loc[mask]
        return self._build_period_report(year_data)

    def category_expense_report(self, year=None, month=None):
        df = self.db.get_all_transactions()
        if year is not None:
            df = df[df["date"].dt.year == year]
        if month is not None:
            df = df[df["date"].dt.month == month]
        expenses = df[df["type"] == "Expense"].copy()
        if expenses.empty:
            return pd.DataFrame(columns=["category", "amount"])
        category_totals = expenses.groupby("category")["amount"].sum().reset_index()
        category_totals = category_totals.sort_values(by="amount", ascending=False)
        return category_totals

    def income_vs_expense(self):
        df = self.db.get_all_transactions().copy()
        summary = df.groupby("type")["amount"].sum().reindex(["Income", "Expense"], fill_value=0)
        return summary

    def monthly_trend(self):
        df = self.db.get_all_transactions().copy()
        if df.empty:
            return pd.DataFrame(columns=["month", "income", "expense", "savings"])
        df["month"] = df["date"].dt.to_period("M").astype(str)
        monthly = df.groupby(["month", "type"])["amount"].sum().unstack(fill_value=0)
        monthly = monthly.reset_index()
        monthly["savings"] = monthly.get("Income", 0) - monthly.get("Expense", 0)
        monthly = monthly.fillna(0)
        return monthly

    def expense_distribution(self, year=None, month=None):
        return self.category_expense_report(year=year, month=month)

    def _build_period_report(self, df):
        income = df.loc[df["type"] == "Income", "amount"].sum()
        expense = df.loc[df["type"] == "Expense", "amount"].sum()
        savings = income - expense
        report = {
            "income": round(income, 2),
            "expense": round(expense, 2),
            "savings": round(savings, 2),
            "transaction_count": len(df),
            "savings_percentage": round((savings / income) * 100, 2) if income > 0 else 0.0,
            "category_report": self.category_expense_report(
                year=int(df["date"].dt.year.iloc[0]) if not df.empty else None,
                month=int(df["date"].dt.month.iloc[0]) if not df.empty else None,
            ),
        }
        return report
