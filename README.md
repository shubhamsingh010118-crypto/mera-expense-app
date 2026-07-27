# Personal Expense Tracker and Analyzer (Pure Python / Streamlit version)

A fully working Personal Expense Tracker and Analyzer written **entirely in
Python** — no HTML, CSS, or JavaScript files. [Streamlit](https://streamlit.io)
turns the single Python script into an interactive web dashboard that opens
in your browser.

## Features
- User registration & login (passwords hashed with `hashlib` + random salt,
  standard library only — no extra security package needed)
- Add expenses under categories: Food, Travel, Shopping, Bills,
  Entertainment, Health, Education, Other
- **Dashboard:**
  - Total spent, this month's spending, total transactions, top category
  - Category-wise Pie chart (Matplotlib)
  - Category-wise Bar chart (Matplotlib + Pandas)
  - Monthly spending trend Line chart (Matplotlib)
  - Spending Analysis: average daily spend, average weekly spend, highest
    single expense
  - Recent transactions table
- **Analyzer page:** filter by category and date range, see filtered
  totals/averages, and delete any transaction
- **Export Data page:** download all expenses as a CSV file
- Each user only sees their own data (multi-user support via SQLite)

## Tech Stack (100% Python)
- **App framework / UI:** Streamlit (turns Python code directly into a web
  dashboard — no templates needed)
- **Database:** SQLite (via Python's built-in `sqlite3` module)
- **Data analysis:** Pandas (grouping, filtering, aggregating expenses)
- **Charts:** Matplotlib (rendered inside Streamlit using `st.pyplot`)
- **Password hashing:** Python's built-in `hashlib` + `secrets` modules

## Project Structure
```
expense_tracker_streamlit/
├── app.py               # The entire application (UI + logic + database)
├── requirements.txt     # Python dependencies
└── expense_tracker.db   # SQLite database (auto-created on first run)
```

## How to Run

1. **Install Python** (3.9+ recommended) if not already installed.

2. **Open a terminal in this folder** and install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   (If `pip` is not recognized on Windows, use `python -m pip install -r requirements.txt`)

3. **Run the app:**
   ```bash
   streamlit run app.py
   ```

4. Streamlit will automatically open your browser at:
   ```
   http://localhost:8501
   ```
   If it doesn't open automatically, copy that URL into your browser.

5. Go to the **Sign Up** tab, create an account, then log in from the
   **Login** tab. Use the sidebar to move between Dashboard, Add Expense,
   Analyzer, and Export Data.

## Notes for your Project Report / Viva
- This version has **no separate HTML/CSS/JS files** — the entire UI
  (forms, tables, charts, navigation) is generated directly from Python
  code using Streamlit's widgets (`st.form`, `st.selectbox`,
  `st.dataframe`, `st.metric`, etc.).
- Streamlit automatically re-runs the script from top to bottom whenever
  the user interacts with a widget — that's how the dashboard stays live.
- `st.session_state` is used to remember which user is logged in across
  those re-runs (Streamlit has no built-in login system, so this project
  implements one manually with SQLite + hashed passwords).
- Charts are still genuinely "Python charts" — Matplotlib figures are
  built in Python and displayed with `st.pyplot(fig)`.
- Data analysis (grouping by category, monthly trends, averages) is done
  with Pandas `groupby()`, exactly like you'd do in a data-analysis
  notebook — which fits well with the "Analyzer" part of the project name.

## Possible Extensions (for extra marks)
- Monthly budget limit with warning when exceeded
- Edit existing expenses (currently supports add/delete)
- Recurring expenses (rent, subscriptions)
- Deploy for free on [Streamlit Community Cloud](https://streamlit.io/cloud)
  to get a live shareable link
