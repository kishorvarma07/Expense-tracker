import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from database import FinanceDatabase
from transactions import TransactionManager
from reports import ReportGenerator
from charts import ChartBuilder

class FinanceDashboardApp(tk.Tk):
    """Main application window for the Personal Finance Dashboard."""

    DEFAULT_CATEGORIES = [
        "Salary",
        "Business",
        "Investments",
        "Freelance",
        "Groceries",
        "Rent",
        "Utilities",
        "Transport",
        "Dining",
        "Entertainment",
        "Education",
        "Healthcare",
        "Savings",
        "Miscellaneous",
    ]

    def __init__(self):
        super().__init__()
        self.title("Personal Finance Dashboard")
        self.geometry("1180x720")
        self.minsize(1020, 640)
        self.current_view = "dashboard"
        self.current_theme = "light"
        self.budget_goal = 2500.0

        self.db = FinanceDatabase()
        self.tx = TransactionManager(self.db)
        self.report = ReportGenerator(self.db)

        self.style = ttk.Style(self)
        self.create_styles()
        self.build_ui()
        self.show_dashboard()

    def create_styles(self):
        colors = {
            "light": {
                "bg": "#F4F7FB",
                "panel": "#FFFFFF",
                "sidebar_bg": "#2F3E75",
                "sidebar_fg": "#FFFFFF",
                "button_bg": "#4A6CF7",
                "button_fg": "#FFFFFF",
                "text": "#333333",
                "card_bg": "#FFFFFF",
                "entry_bg": "#FFFFFF",
                "row_bg": "#F8F9FC",
            },
            "dark": {
                "bg": "#1E2330",
                "panel": "#2C3245",
                "sidebar_bg": "#121827",
                "sidebar_fg": "#E2E8F0",
                "button_bg": "#4F46E5",
                "button_fg": "#FFFFFF",
                "text": "#E2E8F0",
                "card_bg": "#232B3E",
                "entry_bg": "#2A3242",
                "row_bg": "#292F3F",
            },
        }[self.current_theme]

        self.configure(bg=colors["bg"])
        self.style.theme_use("clam")
        self.style.configure("TFrame", background=colors["bg"])
        self.style.configure("Sidebar.TFrame", background=colors["sidebar_bg"])
        self.style.configure("Card.TFrame", background=colors["card_bg"], relief="flat")
        self.style.configure("TLabel", background=colors["bg"], foreground=colors["text"], font=("Segoe UI", 10))
        self.style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"), foreground=colors["text"], background=colors["bg"])
        self.style.configure("SidebarTitle.TLabel", font=("Segoe UI", 16, "bold"), foreground=colors["sidebar_fg"], background=colors["sidebar_bg"])
        self.style.configure("TButton", background=colors["button_bg"], foreground=colors["button_fg"], font=("Segoe UI", 10, "bold"), borderwidth=0)
        self.style.map("TButton", background=[("active", colors["button_bg"])])
        self.style.configure("TEntry", fieldbackground=colors["entry_bg"], foreground=colors["text"])
        self.style.configure("Treeview", background=colors["panel"], fieldbackground=colors["panel"], foreground=colors["text"], rowheight=26)
        self.style.configure("Treeview.Heading", background=colors["button_bg"], foreground=colors["button_fg"], font=("Segoe UI", 10, "bold"))
        self.style.configure("TCombobox", fieldbackground=colors["entry_bg"], background=colors["entry_bg"], foreground=colors["text"])
        self.style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"), background=colors["bg"], foreground=colors["text"])
        self.style.configure("CardHeader.TLabel", font=("Segoe UI", 12, "bold"), background=colors["card_bg"], foreground=colors["text"])

        self.sidebar_bg = colors["sidebar_bg"]
        self.panel_bg = colors["panel"]
        self.card_bg = colors["card_bg"]
        self.text_color = colors["text"]
        self.button_bg = colors["button_bg"]
        self.button_fg = colors["button_fg"]
        self.entry_bg = colors["entry_bg"]

    def build_ui(self):
        self.sidebar_frame = ttk.Frame(self, style="Sidebar.TFrame", width=240)
        self.sidebar_frame.pack(side="left", fill="y")

        self.main_frame = ttk.Frame(self, style="TFrame")
        self.main_frame.pack(side="right", fill="both", expand=True)

        self.build_sidebar()

    def build_sidebar(self):
        self.sidebar_frame.pack_propagate(False)
        logo = ttk.Label(self.sidebar_frame, text="Finance Desk", style="SidebarTitle.TLabel")
        logo.pack(pady=(24, 20), padx=16)

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Add Income", lambda: self.show_transaction_form("Income")),
            ("Add Expense", lambda: self.show_transaction_form("Expense")),
            ("Transaction History", self.show_history),
            ("Reports", self.show_reports),
            ("Charts", self.show_charts),
            ("Settings", self.show_settings),
        ]

        for text, command in buttons:
            button = ttk.Button(self.sidebar_frame, text=text, command=command, style="TButton")
            button.pack(fill="x", padx=16, pady=6)

        self.theme_button = ttk.Button(self.sidebar_frame, text="Switch Theme", command=self.toggle_theme, style="TButton")
        self.theme_button.pack(fill="x", padx=16, pady=(18, 12))

    def clear_main(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def refresh_dashboard(self):
        if self.current_view == "dashboard":
            self.show_dashboard()
        elif self.current_view == "history":
            self.show_history()
        elif self.current_view == "reports":
            self.show_reports()
        elif self.current_view == "charts":
            self.show_charts()
        elif self.current_view == "settings":
            self.show_settings()

    def get_category_suggestions(self):
        categories = set(self.DEFAULT_CATEGORIES)
        categories.update(self.db.get_categories("Income"))
        categories.update(self.db.get_categories("Expense"))
        return sorted([category for category in categories if category])

    def show_dashboard(self):
        self.current_view = "dashboard"
        self.clear_main()
        summary = self.report.get_summary()

        header = ttk.Label(self.main_frame, text="Dashboard Home", style="Title.TLabel")
        header.pack(anchor="nw", pady=(16, 10), padx=20)

        cards_frame = ttk.Frame(self.main_frame, style="TFrame")
        cards_frame.pack(fill="x", padx=20)

        self.create_dashboard_card(cards_frame, "Total Income", f"${summary['income']:.2f}")
        self.create_dashboard_card(cards_frame, "Total Expenses", f"${summary['expense']:.2f}")
        self.create_dashboard_card(cards_frame, "Total Savings", f"${summary['savings']:.2f}")
        self.create_dashboard_card(cards_frame, "Transactions", f"{summary['transactions']}")
        self.create_dashboard_card(cards_frame, "Savings %", f"{summary['savings_percentage']}%")
        self.create_dashboard_card(cards_frame, "Health Score", f"{summary['health_score']} / 100")

        progress_frame = ttk.Frame(self.main_frame, style="TFrame")
        progress_frame.pack(fill="x", padx=20, pady=(18, 0))

        budget_title = ttk.Label(progress_frame, text="Budget Goal Tracking", style="Header.TLabel")
        budget_title.pack(anchor="w", pady=(0, 10))

        progress = int(min(100, (summary["savings"] / self.budget_goal * 100) if self.budget_goal > 0 else 0))
        goal_label = ttk.Label(progress_frame, text=f"Saving progress toward ${self.budget_goal:.2f} goal: {progress}%", style="TLabel")
        goal_label.pack(anchor="w")

        progress_bar = ttk.Progressbar(progress_frame, value=progress, maximum=100)
        progress_bar.pack(fill="x", pady=8)

        cards_frame2 = ttk.Frame(self.main_frame, style="TFrame")
        cards_frame2.pack(fill="x", padx=20, pady=(10, 20))

        notice = ttk.Label(cards_frame2, text="Use the side menu to add income, expenses, review history, and generate reports.", style="TLabel")
        notice.pack(anchor="w")

    def create_dashboard_card(self, parent, title, value):
        card = ttk.Frame(parent, style="Card.TFrame", padding=14)
        card.pack(side="left", expand=True, fill="both", padx=8, pady=4)
        title_label = ttk.Label(card, text=title, style="CardHeader.TLabel")
        title_label.pack(anchor="w")
        value_label = ttk.Label(card, text=value, font=("Segoe UI", 18, "bold"), background=self.card_bg, foreground=self.text_color)
        value_label.pack(anchor="w", pady=(8, 0))

    def show_transaction_form(self, tx_type):
        self.current_view = "transaction"
        self.clear_main()
        self.category_values = self.get_category_suggestions()

        title = ttk.Label(self.main_frame, text=f"Add {tx_type}", style="Title.TLabel")
        title.pack(anchor="nw", pady=(16, 10), padx=20)

        form_frame = ttk.Frame(self.main_frame, style="TFrame", padding=16)
        form_frame.pack(fill="x", padx=20, pady=10)

        date_label = ttk.Label(form_frame, text="Date (YYYY-MM-DD):", style="TLabel")
        date_label.grid(row=0, column=0, sticky="w", pady=8)
        self.entry_date = ttk.Entry(form_frame)
        self.entry_date.grid(row=0, column=1, sticky="ew", pady=8)
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))

        category_label = ttk.Label(form_frame, text="Category:", style="TLabel")
        category_label.grid(row=1, column=0, sticky="w", pady=8)
        self.combo_category = ttk.Combobox(form_frame, values=self.category_values, state="normal")
        self.combo_category.grid(row=1, column=1, sticky="ew", pady=8)

        amount_label = ttk.Label(form_frame, text="Amount:", style="TLabel")
        amount_label.grid(row=2, column=0, sticky="w", pady=8)
        self.entry_amount = ttk.Entry(form_frame)
        self.entry_amount.grid(row=2, column=1, sticky="ew", pady=8)

        description_label = ttk.Label(form_frame, text="Description:", style="TLabel")
        description_label.grid(row=3, column=0, sticky="nw", pady=8)
        self.entry_description = ttk.Entry(form_frame)
        self.entry_description.grid(row=3, column=1, sticky="ew", pady=8)

        form_frame.columnconfigure(1, weight=1)

        save_button = ttk.Button(form_frame, text="Save Record", command=lambda: self.save_transaction(tx_type))
        save_button.grid(row=4, column=0, columnspan=2, pady=16)

    def save_transaction(self, tx_type):
        date_text = self.entry_date.get()
        category_text = self.combo_category.get() or self.combo_category.get()
        amount_text = self.entry_amount.get()
        description_text = self.entry_description.get()

        try:
            if tx_type == "Income":
                self.tx.add_income(date_text, category_text, amount_text, description_text)
            else:
                self.tx.add_expense(date_text, category_text, amount_text, description_text)

            self.db.data = self.db.load_data()
            self.category_values = self.get_category_suggestions()
            messagebox.showinfo("Success", f"{tx_type} added successfully.")
            self.show_dashboard()
        except Exception as exc:
            messagebox.showerror("Validation Error", str(exc))

    def show_history(self):
        self.current_view = "history"
        self.clear_main()

        header = ttk.Label(self.main_frame, text="Transaction History", style="Title.TLabel")
        header.pack(anchor="nw", pady=(16, 10), padx=20)

        filter_frame = ttk.Frame(self.main_frame, style="TFrame", padding=10)
        filter_frame.pack(fill="x", padx=20, pady=(0, 10))

        search_label = ttk.Label(filter_frame, text="Search:", style="TLabel")
        search_label.grid(row=0, column=0, sticky="w", padx=4)
        self.search_entry = ttk.Entry(filter_frame)
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=4)

        date_from_label = ttk.Label(filter_frame, text="From:", style="TLabel")
        date_from_label.grid(row=0, column=2, sticky="w", padx=4)
        self.from_entry = ttk.Entry(filter_frame)
        self.from_entry.grid(row=0, column=3, sticky="ew", padx=4)

        date_to_label = ttk.Label(filter_frame, text="To:", style="TLabel")
        date_to_label.grid(row=0, column=4, sticky="w", padx=4)
        self.to_entry = ttk.Entry(filter_frame)
        self.to_entry.grid(row=0, column=5, sticky="ew", padx=4)

        type_label = ttk.Label(filter_frame, text="Type:", style="TLabel")
        type_label.grid(row=1, column=0, sticky="w", padx=4, pady=8)
        self.type_combo = ttk.Combobox(filter_frame, values=["", "Income", "Expense"], state="readonly")
        self.type_combo.grid(row=1, column=1, sticky="ew", padx=4, pady=8)

        category_label = ttk.Label(filter_frame, text="Category:", style="TLabel")
        category_label.grid(row=1, column=2, sticky="w", padx=4, pady=8)
        self.category_combo = ttk.Combobox(filter_frame, values=self.get_category_suggestions(), state="normal")
        self.category_combo.grid(row=1, column=3, sticky="ew", padx=4, pady=8)

        search_button = ttk.Button(filter_frame, text="Filter", command=self.load_history_data)
        search_button.grid(row=1, column=4, padx=4, pady=8)
        clear_button = ttk.Button(filter_frame, text="Clear", command=self.clear_history_filters)
        clear_button.grid(row=1, column=5, padx=4, pady=8)

        for index in range(6):
            filter_frame.columnconfigure(index, weight=1)

        table_frame = ttk.Frame(self.main_frame, style="TFrame")
        table_frame.pack(fill="both", expand=True, padx=20)

        columns = ["id", "date", "type", "category", "amount", "description"]
        self.history_table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        for column in columns:
            self.history_table.heading(column, text=column.title())
            self.history_table.column(column, anchor="w", width=120)

        self.history_table.column("description", width=250)
        self.history_table.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.history_table.yview)
        scrollbar.pack(side="right", fill="y")
        self.history_table.configure(yscrollcommand=scrollbar.set)

        action_frame = ttk.Frame(self.main_frame, style="TFrame")
        action_frame.pack(fill="x", padx=20, pady=12)

        edit_button = ttk.Button(action_frame, text="Edit Selected", command=self.on_edit_transaction)
        edit_button.pack(side="left", padx=4)
        delete_button = ttk.Button(action_frame, text="Delete Selected", command=self.on_delete_transaction)
        delete_button.pack(side="left", padx=4)
        refresh_button = ttk.Button(action_frame, text="Refresh", command=self.load_history_data)
        refresh_button.pack(side="left", padx=4)

        self.load_history_data()

    def clear_history_filters(self):
        self.search_entry.delete(0, tk.END)
        self.from_entry.delete(0, tk.END)
        self.to_entry.delete(0, tk.END)
        self.type_combo.set("")
        self.category_combo.set("")
        self.load_history_data()

    def load_history_data(self):
        search_text = self.search_entry.get()
        start_date = self.from_entry.get() or None
        end_date = self.to_entry.get() or None
        tx_type = self.type_combo.get() or None
        category = self.category_combo.get() or None
        try:
            transactions = self.tx.search_transactions(search_text, start_date, end_date, tx_type, category)
        except Exception as exc:
            messagebox.showerror("Filter Error", str(exc))
            return

        self.history_table.delete(*self.history_table.get_children())
        if transactions.empty:
            return

        for _, row in transactions.iterrows():
            self.history_table.insert(
                "",
                "end",
                values=(
                    int(row["id"]),
                    row["date"].strftime("%Y-%m-%d") if not pd.isna(row["date"]) else "",
                    row["type"],
                    row["category"],
                    f"${row['amount']:.2f}",
                    row["description"],
                ),
            )

    def on_edit_transaction(self):
        selected = self.history_table.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a transaction to edit.")
            return
        record = self.history_table.item(selected[0])["values"]
        transaction_id = int(record[0])
        self.open_edit_window(transaction_id)

    def open_edit_window(self, transaction_id):
        try:
            transaction = self.tx.get_transaction(transaction_id)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
            return

        window = tk.Toplevel(self)
        window.title("Edit Transaction")
        window.geometry("420x320")
        window.configure(bg=self.card_bg)
        window.transient(self)
        window.grab_set()

        fields = [
            ("Date (YYYY-MM-DD):", transaction["date"].strftime("%Y-%m-%d") if not pd.isna(transaction["date"]) else ""),
            ("Type:", transaction["type"]),
            ("Category:", transaction["category"]),
            ("Amount:", str(transaction["amount"])),
            ("Description:", transaction["description"]),
        ]

        entries = {}
        for index, (label_text, default_value) in enumerate(fields):
            label = ttk.Label(window, text=label_text, style="TLabel")
            label.grid(row=index, column=0, sticky="w", padx=12, pady=8)
            if label_text == "Type:":
                entry = ttk.Combobox(window, values=["Income", "Expense"], state="readonly")
                entry.set(default_value)
            elif label_text == "Category:":
                entry = ttk.Combobox(window, values=self.get_category_suggestions(), state="normal")
                entry.set(default_value)
            else:
                entry = ttk.Entry(window)
                entry.insert(0, default_value)
            entry.grid(row=index, column=1, sticky="ew", padx=12, pady=8)
            entries[label_text] = entry

        window.columnconfigure(1, weight=1)
        save_btn = ttk.Button(
            window,
            text="Save Changes",
            command=lambda: self.save_edited_transaction(window, transaction_id, entries),
        )
        save_btn.grid(row=len(fields), column=0, columnspan=2, pady=14)

    def save_edited_transaction(self, window, transaction_id, entries):
        try:
            self.tx.edit_transaction(
                transaction_id,
                entries["Date (YYYY-MM-DD):"].get(),
                entries["Type:"].get(),
                entries["Category:"].get(),
                entries["Amount:"].get(),
                entries["Description:"].get(),
            )
            self.db.data = self.db.load_data()
            self.category_values = self.get_category_suggestions()
            messagebox.showinfo("Saved", "Transaction updated successfully.")
            window.destroy()
            self.load_history_data()
            self.refresh_dashboard()
        except Exception as exc:
            messagebox.showerror("Update Error", str(exc))

    def on_delete_transaction(self):
        selected = self.history_table.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a transaction to delete.")
            return

        record = self.history_table.item(selected[0])["values"]
        transaction_id = int(record[0])
        confirmed = messagebox.askyesno("Confirm Delete", "Delete selected transaction permanently?")
        if not confirmed:
            return

        try:
            self.db.delete_transaction(transaction_id)
            self.db.data = self.db.load_data()
            self.category_values = self.get_category_suggestions()
            self.load_history_data()
            self.refresh_dashboard()
            messagebox.showinfo("Deleted", "Transaction removed.")
        except Exception as exc:
            messagebox.showerror("Delete Error", str(exc))

    def show_reports(self):
        self.current_view = "reports"
        self.clear_main()

        header = ttk.Label(self.main_frame, text="Reports", style="Title.TLabel")
        header.pack(anchor="nw", pady=(16, 10), padx=20)

        settings = ttk.Frame(self.main_frame, style="TFrame", padding=10)
        settings.pack(fill="x", padx=20, pady=(0, 10))

        year_label = ttk.Label(settings, text="Year:", style="TLabel")
        year_label.grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.report_year = tk.StringVar(value=str(datetime.now().year))
        year_options = self.get_year_options()
        self.year_combo = ttk.Combobox(settings, values=year_options, textvariable=self.report_year, state="readonly")
        self.year_combo.grid(row=0, column=1, sticky="ew", padx=4, pady=4)

        month_label = ttk.Label(settings, text="Month:", style="TLabel")
        month_label.grid(row=0, column=2, sticky="w", padx=4, pady=4)
        self.report_month = tk.StringVar(value="All")
        self.month_combo = ttk.Combobox(settings, values=["All"] + [str(i) for i in range(1, 13)], textvariable=self.report_month, state="readonly")
        self.month_combo.grid(row=0, column=3, sticky="ew", padx=4, pady=4)

        generate_button = ttk.Button(settings, text="Generate", command=self.load_report_data)
        generate_button.grid(row=0, column=4, sticky="w", padx=4, pady=4)

        settings.columnconfigure(1, weight=1)
        settings.columnconfigure(3, weight=1)

        summary_frame = ttk.Frame(self.main_frame, style="Card.TFrame", padding=14)
        summary_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.report_income_label = ttk.Label(summary_frame, text="Total Income: $0.00", style="CardHeader.TLabel")
        self.report_income_label.grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.report_expense_label = ttk.Label(summary_frame, text="Total Expense: $0.00", style="CardHeader.TLabel")
        self.report_expense_label.grid(row=0, column=1, sticky="w", padx=8, pady=4)
        self.report_savings_label = ttk.Label(summary_frame, text="Total Savings: $0.00", style="CardHeader.TLabel")
        self.report_savings_label.grid(row=0, column=2, sticky="w", padx=8, pady=4)
        self.report_transactions_label = ttk.Label(summary_frame, text="Transactions: 0", style="CardHeader.TLabel")
        self.report_transactions_label.grid(row=0, column=3, sticky="w", padx=8, pady=4)

        self.category_frame = ttk.Frame(self.main_frame, style="TFrame")
        self.category_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        category_label = ttk.Label(self.category_frame, text="Category-wise Expense Report", style="Header.TLabel")
        category_label.pack(anchor="w", pady=(0, 10))

        self.report_table = ttk.Treeview(self.category_frame, columns=("category", "amount"), show="headings", selectmode="none")
        self.report_table.heading("category", text="Category")
        self.report_table.heading("amount", text="Amount")
        self.report_table.column("category", width=240)
        self.report_table.column("amount", width=160)
        self.report_table.pack(fill="both", expand=True, side="left")

        report_scroll = ttk.Scrollbar(self.category_frame, orient="vertical", command=self.report_table.yview)
        report_scroll.pack(side="right", fill="y")
        self.report_table.configure(yscrollcommand=report_scroll.set)

        export_frame = ttk.Frame(self.main_frame, style="TFrame")
        export_frame.pack(fill="x", padx=20, pady=(0, 14))

        export_csv = ttk.Button(export_frame, text="Export CSV", command=self.export_report_csv)
        export_csv.pack(side="left", padx=4)
        export_excel = ttk.Button(export_frame, text="Export Excel", command=self.export_report_excel)
        export_excel.pack(side="left", padx=4)

        self.load_report_data()

    def get_year_options(self):
        years = self.db.get_all_transactions()["date"].dt.year.dropna().astype(int).unique().tolist()
        years = sorted([int(year) for year in years if year > 0], reverse=True)
        if datetime.now().year not in years:
            years.insert(0, datetime.now().year)
        return [str(year) for year in years]

    def load_report_data(self):
        year = int(self.report_year.get() or datetime.now().year)
        month_text = self.report_month.get()
        month = None if month_text == "All" else int(month_text)

        if month is None:
            report = self.report.yearly_report(year)
        else:
            report = self.report.monthly_report(year, month)

        self.report_income_label.config(text=f"Total Income: ${report['income']:.2f}")
        self.report_expense_label.config(text=f"Total Expense: ${report['expense']:.2f}")
        self.report_savings_label.config(text=f"Total Savings: ${report['savings']:.2f}")
        self.report_transactions_label.config(text=f"Transactions: {report['transaction_count']}")

        self.report_table.delete(*self.report_table.get_children())
        for _, row in report["category_report"].iterrows():
            self.report_table.insert("", "end", values=(row["category"], f"${row['amount']:.2f}"))

    def export_report_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if not path:
            return
        year = int(self.report_year.get() or datetime.now().year)
        month_text = self.report_month.get()
        month = None if month_text == "All" else int(month_text)
        report_frame = self.report.category_expense_report(year=year, month=month)
        report_frame.to_csv(path, index=False)
        messagebox.showinfo("Exported", f"Report saved to {path}")

    def export_report_excel(self):
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")])
        if not path:
            return
        year = int(self.report_year.get() or datetime.now().year)
        month_text = self.report_month.get()
        month = None if month_text == "All" else int(month_text)
        report_frame = self.report.category_expense_report(year=year, month=month)
        try:
            report_frame.to_excel(path, index=False)
            messagebox.showinfo("Exported", f"Report saved to {path}")
        except Exception as exc:
            messagebox.showerror("Export Error", f"Unable to save Excel report: {exc}")

    def show_charts(self):
        self.current_view = "charts"
        self.clear_main()

        header = ttk.Label(self.main_frame, text="Data Visualization", style="Title.TLabel")
        header.pack(anchor="nw", pady=(16, 10), padx=20)

        chart_data = self.db.get_all_transactions()

        chart_frame = ttk.Frame(self.main_frame, style="TFrame")
        chart_frame.pack(fill="both", expand=True, padx=20, pady=10)

        fig1 = ChartBuilder.income_vs_expense_bar(chart_data)
        fig2 = ChartBuilder.expense_distribution_pie(chart_data)
        fig3 = ChartBuilder.monthly_spending_line(chart_data)
        fig4 = ChartBuilder.savings_trend(chart_data)

        self.build_chart_panel(chart_frame, fig1, 0, 0)
        self.build_chart_panel(chart_frame, fig2, 0, 1)
        self.build_chart_panel(chart_frame, fig3, 1, 0)
        self.build_chart_panel(chart_frame, fig4, 1, 1)

    def build_chart_panel(self, parent, figure, row, column):
        panel = ttk.Frame(parent, style="Card.TFrame", padding=10)
        panel.grid(row=row, column=column, sticky="nsew", padx=8, pady=8)
        canvas = FigureCanvasTkAgg(figure, master=panel)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.pack(fill="both", expand=True)
        parent.columnconfigure(column, weight=1)
        parent.rowconfigure(row, weight=1)

    def show_settings(self):
        self.current_view = "settings"
        self.clear_main()

        header = ttk.Label(self.main_frame, text="Settings", style="Title.TLabel")
        header.pack(anchor="nw", pady=(16, 10), padx=20)

        form_frame = ttk.Frame(self.main_frame, style="Card.TFrame", padding=16)
        form_frame.pack(fill="x", padx=20, pady=10)

        goal_label = ttk.Label(form_frame, text="Monthly Budget Goal:", style="TLabel")
        goal_label.grid(row=0, column=0, sticky="w", pady=8)
        self.budget_entry = ttk.Entry(form_frame)
        self.budget_entry.grid(row=0, column=1, sticky="ew", pady=8)
        self.budget_entry.delete(0, tk.END)
        self.budget_entry.insert(0, f"{self.budget_goal:.2f}")

        save_goal = ttk.Button(form_frame, text="Save Goal", command=self.save_budget_goal)
        save_goal.grid(row=1, column=0, columnspan=2, pady=14)

        form_frame.columnconfigure(1, weight=1)

        info_frame = ttk.Frame(self.main_frame, style="Card.TFrame", padding=16)
        info_frame.pack(fill="x", padx=20, pady=(0, 14))

        summary = self.report.get_summary()
        savings_pct = summary["savings_percentage"]
        health_score = summary["health_score"]

        budget_info = ttk.Label(info_frame, text=f"Savings Percentage: {savings_pct}%", style="CardHeader.TLabel")
        health_info = ttk.Label(info_frame, text=f"Financial Health Score: {health_score}/100", style="CardHeader.TLabel")
        budget_info.pack(anchor="w", pady=4)
        health_info.pack(anchor="w", pady=4)

    def save_budget_goal(self):
        value = self.budget_entry.get().strip()
        if not value:
            messagebox.showwarning("Validation", "Please enter a budget goal amount.")
            return
        try:
            goal = float(value)
            if goal <= 0:
                raise ValueError
            self.budget_goal = goal
            messagebox.showinfo("Saved", "Budget goal updated.")
            self.refresh_dashboard()
        except ValueError:
            messagebox.showerror("Invalid Value", "Budget goal must be a positive number.")

    def toggle_theme(self):
        self.current_theme = "dark" if self.current_theme == "light" else "light"
        self.create_styles()
        self.refresh_dashboard()
