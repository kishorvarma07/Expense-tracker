from datetime import datetime
import pandas as pd
from database import FinanceDatabase

class TransactionManager:
    """Manage finance transactions with validation and filtering."""

    def __init__(self, database: FinanceDatabase):
        self.db = database

    def validate_date(self, date_text):
        if not date_text or not str(date_text).strip():
            raise ValueError("Date is required.")
        try:
            return datetime.strptime(str(date_text).strip(), "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError("Date must use the YYYY-MM-DD format.") from exc

    def validate_amount(self, amount_text):
        if amount_text is None or str(amount_text).strip() == "":
            raise ValueError("Amount is required.")
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError("Amount must be greater than zero.")
            return amount
        except ValueError as exc:
            raise ValueError("Amount must be a valid number.") from exc

    def validate_category(self, category_text):
        if not category_text or not str(category_text).strip():
            raise ValueError("Category is required.")
        return str(category_text).strip()

    def validate_description(self, description_text):
        return str(description_text or "").strip()

    def add_income(self, date, category, amount, description=""):
        date_value = self.validate_date(date)
        category_value = self.validate_category(category)
        amount_value = self.validate_amount(amount)
        description_value = self.validate_description(description)
        return self.db.add_transaction(date_value, "Income", category_value, amount_value, description_value)

    def add_expense(self, date, category, amount, description=""):
        date_value = self.validate_date(date)
        category_value = self.validate_category(category)
        amount_value = self.validate_amount(amount)
        description_value = self.validate_description(description)
        return self.db.add_transaction(date_value, "Expense", category_value, amount_value, description_value)

    def edit_transaction(self, tx_id, date, tx_type, category, amount, description=""):
        date_value = self.validate_date(date)
        category_value = self.validate_category(category)
        amount_value = self.validate_amount(amount)
        description_value = self.validate_description(description)
        self.db.update_transaction(tx_id, date_value, tx_type, category_value, amount_value, description_value)

    def get_transaction(self, tx_id):
        all_data = self.db.get_all_transactions()
        selected = all_data[all_data["id"] == tx_id]
        if selected.empty:
            raise KeyError(f"Transaction ID {tx_id} not found")
        return selected.iloc[0].to_dict()

    def search_transactions(self, search_text="", start_date=None, end_date=None, tx_type=None, category=None):
        return self.db.filter_transactions(search_text, start_date, end_date, tx_type, category)

    def sort_transactions(self, by="date", ascending=False):
        df = self.db.get_all_transactions()
        if by not in df.columns:
            by = "date"
        return df.sort_values(by=by, ascending=ascending)
