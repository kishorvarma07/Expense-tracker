# Personal Finance Dashboard

A Python-based mini project for B.Sc. Computer Science students to track income, expenses, savings, and financial health using a modern Flask web UI.

## Features

- Dashboard home with total income, total expenses, total savings, total transactions, savings percentage, and financial health score.
- Add income and expense records with date, category, amount, and description.
- Save and update data in a CSV-backed database.
- View full transaction history with search, sort, edit, delete, and date-range filters.
- Generate monthly and yearly reports.
- Category-wise expense report.
- Income vs Expense bar chart, expense distribution pie chart, monthly spending line chart, and savings trend chart.
- Export reports to CSV and Excel.
- Built-in dark mode and budget goal tracking.
- Automatic category suggestions based on existing entries.

## Project Structure

```
PersonalFinanceDashboard/
│
├── app.py
├── main.py
├── dashboard.py
├── transactions.py
├── reports.py
├── charts.py
├── database.py
├── finance_data.csv
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── form.html
│   ├── history.html
│   ├── reports.html
│   ├── charts.html
│   ├── edit_transaction.html
│   └── settings.html
└── static/
    ├── styles.css
    └── main.js
```

## Installation

1. Install Python 3.10 or newer. Make sure Tkinter is available in your Python installation.
2. Open a terminal in the project folder.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Project

From the project root folder, run the web server:

```bash
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Usage

- Use the sidebar to navigate between Dashboard, Income, Expense, Transaction History, Reports, Charts, and Settings.
- Add records with the correct date format `YYYY-MM-DD`.
- Filter history by search, date range, type, and category.
- Generate reports for a selected year and month or annual summary.
- Export reports using the CSV or Excel buttons.
- Toggle dark mode with the sidebar button.
- Update the monthly budget goal in Settings.

## Notes

- Data is persisted to `finance_data.csv`.
- Excel export requires `openpyxl`.
- The application uses object-oriented design and validation logic to provide stable data handling.
