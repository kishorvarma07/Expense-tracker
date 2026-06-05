import os
import pandas as pd

class FinanceDatabase:
    """A simple CSV-backed financial transaction database."""

    CSV_COLUMNS = ["id", "date", "type", "category", "amount", "description"]

    def __init__(self, csv_path=None):
        self.csv_path = csv_path or os.path.join(os.getcwd(), "finance_data.csv")
        self.data = self.load_data()

    def ensure_csv(self):
        if not os.path.exists(self.csv_path):
            df = pd.DataFrame(columns=self.CSV_COLUMNS)
            df.to_csv(self.csv_path, index=False)
        else:
            try:
                pd.read_csv(self.csv_path)
            except Exception:
                df = pd.DataFrame(columns=self.CSV_COLUMNS)
                df.to_csv(self.csv_path, index=False)

    def load_data(self):
        self.ensure_csv()
        df = pd.read_csv(self.csv_path)

        for column in self.CSV_COLUMNS:
            if column not in df.columns:
                if column == "id":
                    df[column] = range(1, len(df) + 1)
                else:
                    df[column] = ""

        df = df[self.CSV_COLUMNS].copy()
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
        df["category"] = df["category"].fillna("")
        df["description"] = df["description"].fillna("")
        df["type"] = df["type"].fillna("")
        return df

    def save_data(self):
        try:
            df = self.data.copy()
            df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
            df.to_csv(self.csv_path, index=False)
        except Exception as exc:
            raise IOError(f"Unable to save data: {exc}") from exc

    def get_next_id(self):
        if self.data.empty:
            return 1
        return int(self.data["id"].max()) + 1

    def add_transaction(self, date, tx_type, category, amount, description):
        record = {
            "id": self.get_next_id(),
            "date": pd.to_datetime(date),
            "type": tx_type,
            "category": category.strip(),
            "amount": float(amount),
            "description": description.strip(),
        }
        self.data = pd.concat([self.data, pd.DataFrame([record])], ignore_index=True)
        self.save_data()
        return record

    def update_transaction(self, tx_id, date, tx_type, category, amount, description):
        if tx_id not in self.data["id"].values:
            raise KeyError(f"Transaction ID {tx_id} not found")

        mask = self.data["id"] == tx_id
        self.data.loc[mask, ["date", "type", "category", "amount", "description"]] = [
            pd.to_datetime(date),
            tx_type,
            category.strip(),
            float(amount),
            description.strip(),
        ]
        self.save_data()

    def delete_transaction(self, tx_id):
        if tx_id not in self.data["id"].values:
            raise KeyError(f"Transaction ID {tx_id} not found")
        self.data = self.data[self.data["id"] != tx_id].reset_index(drop=True)
        self.save_data()

    def get_all_transactions(self):
        return self.data.copy()

    def filter_transactions(self, search_text="", start_date=None, end_date=None, tx_type=None, category=None):
        df = self.get_all_transactions()
        if tx_type:
            df = df[df["type"] == tx_type]
        if category:
            df = df[df["category"].str.contains(category, case=False, na=False)]
        if search_text:
            search_text = str(search_text).strip()
            mask = (
                df["category"].str.contains(search_text, case=False, na=False)
                | df["description"].str.contains(search_text, case=False, na=False)
                | df["date"].astype(str).str.contains(search_text, na=False)
            )
            df = df[mask]
        if start_date:
            df = df[df["date"] >= pd.to_datetime(start_date)]
        if end_date:
            df = df[df["date"] <= pd.to_datetime(end_date)]
        return df.sort_values(by="date", ascending=False)

    def get_categories(self, tx_type=None):
        df = self.data
        if tx_type:
            df = df[df["type"] == tx_type]
        return sorted(df["category"].dropna().astype(str).unique().tolist())
