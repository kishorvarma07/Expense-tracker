from matplotlib.figure import Figure
import pandas as pd

class ChartBuilder:
    """Build Matplotlib figures for embedded Tkinter charts."""

    @staticmethod
    def income_vs_expense_bar(df: pd.DataFrame):
        summary = df.groupby("type")["amount"].sum().reindex(["Income", "Expense"], fill_value=0)
        figure = Figure(figsize=(5, 3.2), dpi=100)
        ax = figure.add_subplot(111)
        ax.bar(summary.index, summary.values, color=["#4CAF50", "#F44336"])
        ax.set_title("Income vs Expense")
        ax.set_ylabel("Amount")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        return figure

    @staticmethod
    def expense_distribution_pie(df: pd.DataFrame):
        expenses = df[df["type"] == "Expense"].copy()
        if expenses.empty:
            figure = Figure(figsize=(5, 3.2), dpi=100)
            ax = figure.add_subplot(111)
            ax.text(0.5, 0.5, "No expenses to show", ha="center", va="center", fontsize=12)
            ax.axis("off")
            return figure

        category_totals = expenses.groupby("category")["amount"].sum()
        figure = Figure(figsize=(5, 3.2), dpi=100)
        ax = figure.add_subplot(111)
        ax.pie(category_totals.values, labels=category_totals.index, autopct="%.1f%%", startangle=140)
        ax.set_title("Expense Distribution")
        return figure

    @staticmethod
    def monthly_spending_line(df: pd.DataFrame):
        expenses = df[df["type"] == "Expense"].copy()
        if expenses.empty:
            figure = Figure(figsize=(5, 3.2), dpi=100)
            ax = figure.add_subplot(111)
            ax.text(0.5, 0.5, "No expense trend available", ha="center", va="center", fontsize=12)
            ax.axis("off")
            return figure

        spending = (
            expenses.groupby(expenses["date"].dt.to_period("M"))["amount"]
            .sum()
            .sort_index()
        )
        figure = Figure(figsize=(5, 3.2), dpi=100)
        ax = figure.add_subplot(111)
        ax.plot(spending.index.astype(str), spending.values, marker="o", color="#FF9800")
        ax.set_title("Monthly Spending Trend")
        ax.set_ylabel("Amount")
        ax.set_xlabel("Month")
        ax.grid(True, linestyle="--", alpha=0.4)
        figure.tight_layout()
        return figure

    @staticmethod
    def savings_trend(df: pd.DataFrame):
        if df.empty:
            figure = Figure(figsize=(5, 3.2), dpi=100)
            ax = figure.add_subplot(111)
            ax.text(0.5, 0.5, "No savings trend available", ha="center", va="center", fontsize=12)
            ax.axis("off")
            return figure

        monthly = df.copy()
        monthly["month"] = monthly["date"].dt.to_period("M").astype(str)
        pivot = monthly.groupby(["month", "type"])["amount"].sum().unstack(fill_value=0)
        pivot["savings"] = pivot.get("Income", 0) - pivot.get("Expense", 0)
        pivot = pivot.reset_index()
        figure = Figure(figsize=(5, 3.2), dpi=100)
        ax = figure.add_subplot(111)
        ax.plot(pivot["month"], pivot["savings"], marker="o", color="#2196F3")
        ax.set_title("Savings Trend")
        ax.set_ylabel("Savings")
        ax.set_xlabel("Month")
        ax.grid(True, linestyle="--", alpha=0.4)
        figure.tight_layout()
        return figure
