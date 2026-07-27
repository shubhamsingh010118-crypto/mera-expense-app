"""
Personal Expense Tracker and Analyzer (Premium UI Version)
------------------------------------------------------------------------
Features:
    - Sleek, animated, highly responsive Light/Dark UI
    - Streamlit-option-menu for gorgeous sidebar navigation
    - Bootstrap Icons for data visualization
    - Dashboard: totals, Plotly charts, animated metric cards
    - Budget Tracking: set and monitor monthly budgets with progress bar
    - Analyzer: filter by category / date range
    - Import/Export: Upload CSV/Excel, download as CSV/Excel
"""

import sqlite3
import hashlib
import secrets
import random
from datetime import datetime, date, timedelta
import io

import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_option_menu import option_menu

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------
DATABASE = "expense_tracker.db"
CATEGORIES = [
    "Food", "Travel", "Shopping", "Bills",
    "Entertainment", "Health", "Education", "Other"
]

# Set page config
st.set_page_config(
    page_title="Expense Analytics Portal",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------------------------------
# Ultimate Premium CSS Injection
# --------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
    /* Typography & Icon Library */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Dancing+Script:wght@700&display=swap');
    @import url("https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css");
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Animations */
    @keyframes slideUpFade {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes gradientHero {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .animated-element {
        animation: slideUpFade 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }

    /* Clean Modern Hero Section */
    .auth-wrapper {
        text-align: center;
        padding: 40px 20px 10px 20px;
        margin-bottom: 16px;
        animation: slideUpFade 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    
    .hero-title {
        font-family: 'Dancing Script', cursive;
        font-size: 5rem;
        font-weight: 700;
        margin-bottom: 4px;
        color: var(--primary-color);
        text-shadow: 0 4px 12px rgba(0,0,0,0.1);
        line-height: 1.2;
    }
    
    .hero-subtitle {
        font-size: 1.2rem;
        opacity: 0.7;
        font-weight: 500;
        margin-bottom: 0;
    }

    @keyframes gradientForm {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Premium Animated Card UI for Login Forms */
    [data-testid="stForm"] {
        background: linear-gradient(-45deg, rgba(59,130,246,0.04), rgba(139,92,246,0.12), rgba(236,72,153,0.04), rgba(59,130,246,0.08));
        background-size: 400% 400%;
        animation: gradientForm 12s ease infinite;
        backdrop-filter: blur(12px);
        border: 1px solid rgba(128,128,128,0.2);
        border-radius: 24px;
        padding: 32px;
        box-shadow: 0 15px 35px rgba(0,0,0,0.08);
        transition: transform 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275), box-shadow 0.4s ease, border-color 0.4s ease;
    }
    [data-testid="stForm"]:hover {
        transform: translateY(-8px) scale(1.01);
        box-shadow: 0 30px 60px rgba(139,92,246,0.15);
        border-color: rgba(139,92,246,0.4);
    }

    /* Custom Metric Cards */
    .metric-card {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.2);
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 16px rgba(0,0,0,0.03);
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        margin-bottom: 20px;
        position: relative;
        overflow: hidden;
    }
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, var(--primary-color), transparent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-4px) scale(1.01);
        box-shadow: 0 12px 30px rgba(0,0,0,0.1);
        border-color: rgba(128, 128, 128, 0.4);
    }
    .metric-card:hover::before {
        opacity: 1;
    }
    
    .metric-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
    }
    .metric-title {
        color: var(--text-color);
        opacity: 0.6;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-icon {
        font-size: 1.2rem;
        color: var(--primary-color);
        background-color: rgba(128, 128, 128, 0.1);
        padding: 8px;
        border-radius: 8px;
    }
    .metric-value {
        color: var(--text-color);
        font-size: 2.4rem;
        font-weight: 700;
        line-height: 1.1;
        letter-spacing: -0.5px;
    }
    
    /* Headers */
    h1, h2, h3 {
        font-weight: 600 !important;
        letter-spacing: -0.5px;
    }
    
    /* Sidebar styling */
    .sidebar-user-container {
        display: flex;
        justify-content: center;
        padding: 20px 10px;
        margin-bottom: 24px;
    }
    
    .avatar-wrapper {
        position: relative;
        width: 120px;
        height: 120px;
        display: flex;
        justify-content: center;
        align-items: center;
    }

    .avatar-wrapper::before {
        content: '';
        position: absolute;
        top: -3px; right: -3px; bottom: -3px; left: -3px;
        background: conic-gradient(from 0deg, #3b82f6, #8b5cf6, #ec4899, #3b82f6);
        border-radius: 50%;
        z-index: -1;
        animation: spin-ring 4s linear infinite;
    }

    .avatar-wrapper::after {
        content: '';
        position: absolute;
        top: -3px; right: -3px; bottom: -3px; left: -3px;
        background: conic-gradient(from 0deg, #3b82f6, #8b5cf6, #ec4899, #3b82f6);
        border-radius: 50%;
        z-index: -2;
        filter: blur(12px);
        animation: spin-ring 4s linear infinite;
        opacity: 0.7;
    }

    @keyframes spin-ring {
        100% { transform: rotate(360deg); }
    }

    .sidebar-avatar-circle {
        background: #0f172a;
        color: white;
        width: 100%;
        height: 100%;
        border-radius: 50%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1.15rem;
        box-shadow: inset 0 0 20px rgba(0,0,0,0.5);
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
        letter-spacing: 0.5px;
        text-align: center;
        padding: 10px;
        word-break: break-word;
        line-height: 1.2;
        border: 2px solid #1e293b;
        transition: transform 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    
    .avatar-wrapper:hover .sidebar-avatar-circle {
        transform: scale(1.05);
    }

    /* Empty State */
    .empty-state {
        text-align: center;
        padding: 64px 24px;
        border: 2px dashed rgba(128, 128, 128, 0.3);
        border-radius: 16px;
        background-color: rgba(128, 128, 128, 0.02);
        animation: slideUpFade 0.5s ease;
    }
    .empty-state i {
        font-size: 3rem;
        color: var(--primary-color);
        opacity: 0.5;
        margin-bottom: 16px;
    }
</style>
"""

# --------------------------------------------------------------------------
# Database helpers
# --------------------------------------------------------------------------
def get_connection():
    conn = sqlite3.connect(DATABASE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_connection()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        description TEXT,
        expense_date TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    
    CREATE TABLE IF NOT EXISTS budgets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL UNIQUE,
        monthly_budget REAL NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    
    CREATE TABLE IF NOT EXISTS savings_goals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL UNIQUE,
        goal_name TEXT NOT NULL,
        target_amount REAL NOT NULL,
        current_amount REAL NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    );
    """)
    
    # --- Generate Default Pre-Attached Dataset if DB is empty ---
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:
        # Create Demo User
        admin_pass = hash_password("demo123")
        now_str = datetime.now().isoformat()
        
        conn.execute("INSERT INTO users (username, email, password_hash, created_at) VALUES (?, ?, ?, ?)", 
                     ("demo_user", "demo@example.com", admin_pass, now_str))
        user_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        
        # Set Budget and Savings Goal
        conn.execute("INSERT INTO budgets (user_id, monthly_budget, updated_at) VALUES (?, ?, ?)",
                     (user_id, 50000.0, now_str))
        conn.execute("INSERT INTO savings_goals (user_id, goal_name, target_amount, current_amount, updated_at) VALUES (?, ?, ?, ?, ?)",
                     (user_id, "New Car Fund", 300000.0, 85000.0, now_str))
                     
        # Load dataset from attached CSV file
        try:
            import os
            if os.path.exists("expense_dataset.csv"):
                df = pd.read_csv("expense_dataset.csv")
                for _, row in df.iterrows():
                    amt = float(row["Amount"])
                    cat = str(row["Category"])
                    desc = str(row["Description"])
                    exp_date = str(row["Date"])
                    conn.execute("INSERT INTO expenses (user_id, amount, category, description, expense_date, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                                 (user_id, amt, cat, desc, exp_date, now_str))
        except Exception as e:
            print(f"Error loading CSV dataset: {e}")

    conn.commit()
    conn.close()

# --------------------------------------------------------------------------
# Password hashing
# --------------------------------------------------------------------------
def hash_password(password: str, salt: str = None) -> str:
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${digest}"

def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, digest = stored_hash.split('$')
    except ValueError:
        return False
    return hashlib.sha256((salt + password).encode()).hexdigest() == digest

# --------------------------------------------------------------------------
# Auth actions
# --------------------------------------------------------------------------
def register_user(username, email, password):
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM users WHERE username = ? OR email = ?",
        (username, email)
    ).fetchone()
    if existing:
        conn.close()
        return False, "Username or email already registered."

    conn.execute(
        "INSERT INTO users (username, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
        (username, email, hash_password(password), datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    return True, "Account created successfully. Please sign in."

def login_user(username_or_email, password):
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ? OR email = ?",
        (username_or_email, username_or_email.lower())
    ).fetchone()
    conn.close()
    if user and verify_password(password, user['password_hash']):
        return dict(user)
    return None

# --------------------------------------------------------------------------
# Expense & Budget actions
# --------------------------------------------------------------------------
def add_expense(user_id, amount, category, description, expense_date):
    conn = get_connection()
    conn.execute(
        "INSERT INTO expenses (user_id, amount, category, description, expense_date, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, amount, category, description, expense_date, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def update_expense(expense_id, user_id, amount, category, description, expense_date):
    conn = get_connection()
    conn.execute(
        "UPDATE expenses SET amount = ?, category = ?, description = ?, expense_date = ? "
        "WHERE id = ? AND user_id = ?",
        (amount, category, description, expense_date, expense_id, user_id)
    )
    conn.commit()
    conn.close()

def delete_expense(expense_id, user_id):
    conn = get_connection()
    conn.execute(
        "DELETE FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id)
    )
    conn.commit()
    conn.close()

def delete_all_expenses(user_id):
    conn = get_connection()
    conn.execute(
        "DELETE FROM expenses WHERE user_id = ?",
        (user_id,)
    )
    conn.commit()
    conn.close()

def get_expenses_df(user_id, category=None, start_date=None, end_date=None):
    conn = get_connection()
    query = "SELECT * FROM expenses WHERE user_id = ?"
    params = [user_id]

    if category and category != "All":
        query += " AND category = ?"
        params.append(category)
    if start_date:
        query += " AND expense_date >= ?"
        params.append(str(start_date))
    if end_date:
        query += " AND expense_date <= ?"
        params.append(str(end_date))

    query += " ORDER BY expense_date DESC, id DESC"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

def set_budget(user_id, amount):
    conn = get_connection()
    existing = conn.execute("SELECT id FROM budgets WHERE user_id = ?", (user_id,)).fetchone()
    if existing:
        conn.execute("UPDATE budgets SET monthly_budget = ?, updated_at = ? WHERE user_id = ?", 
                     (amount, datetime.now().isoformat(), user_id))
    else:
        conn.execute("INSERT INTO budgets (user_id, monthly_budget, updated_at) VALUES (?, ?, ?)", 
                     (user_id, amount, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_budget(user_id):
    conn = get_connection()
    row = conn.execute("SELECT monthly_budget FROM budgets WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return row['monthly_budget'] if row else 0.0

def set_goal(user_id, name, target, current):
    conn = get_connection()
    existing = conn.execute("SELECT id FROM savings_goals WHERE user_id = ?", (user_id,)).fetchone()
    now = datetime.now().isoformat()
    if existing:
        conn.execute("UPDATE savings_goals SET goal_name = ?, target_amount = ?, current_amount = ?, updated_at = ? WHERE user_id = ?", 
                     (name, target, current, now, user_id))
    else:
        conn.execute("INSERT INTO savings_goals (user_id, goal_name, target_amount, current_amount, updated_at) VALUES (?, ?, ?, ?, ?)", 
                     (user_id, name, target, current, now))
    conn.commit()
    conn.close()

def get_goal(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM savings_goals WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def compute_analysis(df: pd.DataFrame):
    if df.empty:
        return 0.0, 0.0, None, 0

    dates = pd.to_datetime(df['expense_date'])
    span_days = (dates.max() - dates.min()).days + 1
    total = df['amount'].sum()
    avg_daily = total / span_days if span_days > 0 else 0.0
    avg_weekly = avg_daily * 7
    highest_row = df.loc[df['amount'].idxmax()]
    return avg_daily, avg_weekly, highest_row, span_days

# --------------------------------------------------------------------------
# UI Components
# --------------------------------------------------------------------------
def render_metric(title, value, icon_class="bi-wallet2"):
    st.markdown(f"""
        <div class="metric-card animated-element">
            <div class="metric-header">
                <div class="metric-title">{title}</div>
                <i class="bi {icon_class} metric-icon"></i>
            </div>
            <div class="metric-value">{value}</div>
        </div>
    """, unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Chart Rendering (Plotly)
# --------------------------------------------------------------------------
def render_pie_chart(df):
    cat_totals = df.groupby('category')['amount'].sum().reset_index()
    fig = px.pie(
        cat_totals, 
        values='amount', 
        names='category',
        hole=0.6,
        color_discrete_sequence=px.colors.qualitative.Prism
    )
    fig.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(width=1)))
    st.plotly_chart(fig, use_container_width=True, theme="streamlit", config={'displayModeBar': False})

def render_bar_chart(df):
    cat_totals = df.groupby('category')['amount'].sum().sort_values(ascending=True).reset_index()
    fig = px.bar(
        cat_totals, 
        x='amount', 
        y='category', 
        orientation='h',
        color='amount',
        color_continuous_scale='Blues'
    )
    fig.update_layout(xaxis_title="Amount", yaxis_title="", coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True, theme="streamlit", config={'displayModeBar': False})

def render_trend_chart(df):
    trend = df.assign(month=pd.to_datetime(df['expense_date']).dt.strftime('%Y-%m'))
    trend = trend.groupby('month')['amount'].sum().reset_index().sort_values('month')
    
    fig = px.area(
        trend, 
        x='month', 
        y='amount',
        markers=True,
        color_discrete_sequence=['#3b82f6']
    )
    fig.update_layout(xaxis_title="", yaxis_title="Amount", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True, theme="streamlit", config={'displayModeBar': False})

def render_goal_chart(goal):
    target = goal['target_amount']
    current = goal['current_amount']
    remaining = target - current
    if remaining < 0: remaining = 0
    
    data = pd.DataFrame({'Category': ['Saved', 'Remaining'], 'Amount': [current, remaining]})
    fig = px.pie(
        data,
        values='Amount',
        names='Category',
        hole=0.7,
        color='Category',
        color_discrete_map={'Saved': '#10b981', 'Remaining': 'rgba(128,128,128,0.1)'}
    )
    fig.update_traces(textinfo='none', hoverinfo='label+value', sort=False)
    
    percentage = (current / target) * 100 if target > 0 else 0
    fig.update_layout(
        showlegend=False,
        annotations=[dict(text=f"{percentage:.1f}%", x=0.5, y=0.5, font_size=24, showarrow=False, font=dict(color='#10b981'))],
        margin=dict(t=0, b=0, l=0, r=0),
        height=200
    )
    st.plotly_chart(fig, use_container_width=True, theme="streamlit", config={'displayModeBar': False})

def render_calendar_heatmap(df):
    if df.empty:
        return
        
    temp = df.copy()
    temp['date'] = pd.to_datetime(temp['expense_date'])
    
    daily = temp.groupby('date')['amount'].sum().reset_index()
    daily['weekday'] = daily['date'].dt.weekday
    daily['week'] = daily['date'].dt.isocalendar().week
    daily['year'] = daily['date'].dt.year
    daily['week_id'] = daily['year'].astype(str) + "-W" + daily['week'].astype(str).str.zfill(2)
    
    heatmap_data = daily.pivot(index='weekday', columns='week_id', values='amount').fillna(0)
    for i in range(7):
        if i not in heatmap_data.index:
            heatmap_data.loc[i] = 0
            
    heatmap_data = heatmap_data.sort_index(ascending=False) # Reverse so Mon is top
    day_names = ["Sun", "Sat", "Fri", "Thu", "Wed", "Tue", "Mon"]
    
    fig = px.imshow(
        heatmap_data.values,
        labels=dict(x="Week", y="Day", color="Amount Spent"),
        x=heatmap_data.columns,
        y=day_names,
        color_continuous_scale="Greens",
        aspect="auto"
    )
    
    fig.update_layout(
        xaxis_title="",
        yaxis_title="",
        coloraxis_showscale=False,
        margin=dict(t=20, b=20, l=20, r=20)
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=False)
    
    st.plotly_chart(fig, use_container_width=True, theme="streamlit", config={'displayModeBar': False})

# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------
if 'user' not in st.session_state:
    st.session_state.user = None

def logout():
    st.session_state.user = None

# --------------------------------------------------------------------------
# Views
# --------------------------------------------------------------------------
def show_auth_screen():
    st.markdown("""
        <div class="auth-wrapper">
            <div style="font-size: 3.5rem; background: -webkit-linear-gradient(135deg, #1e3a8a, #3b82f6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: -10px; animation: slideUpFade 0.5s ease;">
                <i class="bi bi-shield-lock-fill"></i>
            </div>
            <h1 class="hero-title">ExpenseTracker</h1>
            <p class="hero-subtitle">Intelligent financial insights at your fingertips.</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        tab_login, tab_register = st.tabs(["Secure Sign In", "Create Account"])

        with tab_login:
            with st.form("login_form"):
                st.markdown("<h3 style='text-align: center; font-weight: 600; margin-bottom: 5px;'>Welcome Back</h3>", unsafe_allow_html=True)
                st.markdown("<p style='text-align: center; opacity: 0.6; font-size: 0.95rem; margin-bottom: 24px;'>Enter your credentials to access your dashboard.</p>", unsafe_allow_html=True)
                
                username = st.text_input("Username or Email", placeholder="e.g., demo_user")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                
                st.markdown("<br>", unsafe_allow_html=True)
                submitted = st.form_submit_button("Access Account", use_container_width=True, type="primary")

                if submitted:
                    if not username or not password:
                        st.error("Please provide both credentials.")
                    else:
                        user = login_user(username.strip(), password)
                        if user:
                            st.session_state.user = user
                            st.rerun()
                        else:
                            st.error("Invalid credentials provided.")

        with tab_register:
            with st.form("register_form"):
                st.markdown("<h3 style='text-align: center; font-weight: 600; margin-bottom: 5px;'>Join Now</h3>", unsafe_allow_html=True)
                st.markdown("<p style='text-align: center; opacity: 0.6; font-size: 0.95rem; margin-bottom: 24px;'>Create an account to take control of your finances.</p>", unsafe_allow_html=True)
                
                new_username = st.text_input("Username")
                new_email = st.text_input("Email Address")
                new_password = st.text_input("Password", type="password", placeholder="At least 6 characters")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Repeat your password")
                
                st.markdown("<br>", unsafe_allow_html=True)
                submitted = st.form_submit_button("Create Account", use_container_width=True, type="primary")

                if submitted:
                    if not new_username or not new_email or not new_password:
                        st.error("All fields are required.")
                    elif new_password != confirm_password:
                        st.error("Passwords do not match.")
                    elif len(new_password) < 6:
                        st.error("Password must be at least 6 characters.")
                    else:
                        ok, msg = register_user(
                            new_username.strip(), new_email.strip().lower(), new_password
                        )
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)

def show_dashboard(user_id):
    st.markdown("""
        <style>
        .metric-card { border-top: 3px solid #10b981; }
        .metric-icon { color: #10b981; background-color: rgba(16, 185, 129, 0.1); }
        [data-testid="stPopover"] button { border-color: #10b981; color: #10b981; }
        [data-testid="stForm"] {
            background: linear-gradient(-45deg, rgba(16,185,129,0.04), rgba(52,211,153,0.08), rgba(16,185,129,0.04), rgba(110,231,183,0.08)) !important;
            border-color: rgba(16,185,129,0.2) !important;
        }
        [data-testid="stForm"]:hover {
            box-shadow: 0 30px 60px rgba(16,185,129,0.15) !important;
            border-color: rgba(16,185,129,0.4) !important;
        }
        </style>
    """, unsafe_allow_html=True)
    st.markdown("<h2 class='animated-element' style='color: #10b981;'><i class='bi bi-grid-1x2-fill'></i> Overview Dashboard</h2>", unsafe_allow_html=True)
    
    df_all = get_expenses_df(user_id)
    budget = get_budget(user_id)
    
    total_spent = df_all['amount'].sum() if not df_all.empty else 0.0
    total_count = len(df_all)

    current_month = date.today().strftime('%Y-%m')
    if not df_all.empty:
        month_mask = df_all['expense_date'].str.startswith(current_month)
        month_spent = df_all.loc[month_mask, 'amount'].sum()
        cat_totals = df_all.groupby('category')['amount'].sum().sort_values(ascending=False)
        top_category = cat_totals.index[0]
    else:
        month_spent = 0.0
        top_category = "N/A"

    # Top Metrics with Icons
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric("Total Expenditure", f"₹{total_spent:,.2f}", "bi-bank")
    with col2:
        render_metric("Current Month", f"₹{month_spent:,.2f}", "bi-calendar-check")
    with col3:
        render_metric("Transactions", str(total_count), "bi-receipt")
    with col4:
        render_metric("Primary Category", top_category, "bi-pie-chart")

    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Budget Tracker Section
    st.markdown("<h3 class='animated-element' style='color: #10b981;'><i class='bi bi-wallet2'></i> Monthly Budget Status</h3>", unsafe_allow_html=True)
    col_b1, col_b2 = st.columns([3, 1])
    with col_b1:
        if budget > 0:
            progress = min(month_spent / budget, 1.0)
            if month_spent > budget:
                st.error(f"**Over Budget!** You have spent ₹{month_spent:,.2f} of your ₹{budget:,.2f} budget.")
                st.progress(progress)
            else:
                st.success(f"**On Track:** You have spent ₹{month_spent:,.2f} of your ₹{budget:,.2f} budget.")
                st.progress(progress)
        else:
            st.info("No monthly budget set. Configure one to track your spending limits.")
            
    with col_b2:
        with st.popover("Configure Budget", use_container_width=True):
            st.write("Set your monthly spending limit.")
            new_budget = st.number_input("Monthly Budget (₹)", min_value=0.0, value=float(budget), step=1000.0)
            if st.button("Save Budget"):
                set_budget(user_id, new_budget)
                st.success("Budget updated!")
                st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Savings Goal Tracker
    st.markdown("<h3 class='animated-element' style='color: #10b981;'><i class='bi bi-piggy-bank'></i> Piggy Bank Goal</h3>", unsafe_allow_html=True)
    goal = get_goal(user_id)
    
    col_g1, col_g2, col_g3 = st.columns([2, 1, 1])
    with col_g1:
        if goal:
            st.markdown(f"**Goal Target:** {goal['goal_name']}")
            st.markdown(f"**Progress:** ₹{goal['current_amount']:,.2f} / ₹{goal['target_amount']:,.2f}")
            st.progress(min(goal['current_amount'] / goal['target_amount'], 1.0) if goal['target_amount'] > 0 else 0)
        else:
            st.info("No savings goal active. Set a goal to track your savings!")
            
    with col_g2:
        if goal:
            render_goal_chart(goal)
            
    with col_g3:
        with st.popover("Manage Goal", use_container_width=True):
            st.write("Update your piggy bank goal.")
            with st.form("goal_form"):
                g_name = st.text_input("Goal Name", value=goal['goal_name'] if goal else "")
                g_target = st.number_input("Target (₹)", min_value=0.0, value=float(goal['target_amount']) if goal else 10000.0, step=500.0)
                g_current = st.number_input("Saved (₹)", min_value=0.0, value=float(goal['current_amount']) if goal else 0.0, step=500.0)
                if st.form_submit_button("Save Goal", use_container_width=True):
                    if g_name and g_target > 0:
                        set_goal(user_id, g_name, g_target, g_current)
                        st.success("Goal saved!")
                        st.rerun()
                    else:
                        st.error("Invalid goal details.")

    st.markdown("<hr>", unsafe_allow_html=True)

    if not df_all.empty:
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("<h3 class='animated-element' style='color: #10b981;'><i class='bi bi-pie-chart'></i> Distribution by Category</h3>", unsafe_allow_html=True)
            render_pie_chart(df_all)
        with col_b:
            st.markdown("<h3 class='animated-element' style='color: #10b981;'><i class='bi bi-bar-chart'></i> Category Expenditure</h3>", unsafe_allow_html=True)
            render_bar_chart(df_all)

        st.markdown("<h3 class='animated-element' style='color: #10b981;'><i class='bi bi-graph-up'></i> Monthly Trend Analysis</h3>", unsafe_allow_html=True)
        render_trend_chart(df_all)

        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("<h3 class='animated-element' style='color: #10b981;'><i class='bi bi-clock-history'></i> Recent Transactions</h3>", unsafe_allow_html=True)
        
        recent = df_all.head(8)[['expense_date', 'category', 'description', 'amount']]
        recent.columns = ['Date', 'Category', 'Description', 'Amount (₹)']
        
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        # Animated Professional Empty State
        st.markdown("""
            <div class="empty-state">
                <i class="bi bi-inboxes"></i>
                <h3 style="opacity: 0.8; margin-bottom: 8px;">No Financial Data Available</h3>
                <p style="opacity: 0.6; margin: 0;">Navigate to 'Record Expense' or 'Import Data' to populate the dashboard.</p>
            </div>
        """, unsafe_allow_html=True)

def show_add_expense(user_id):
    st.markdown("""
        <style>
        [data-testid="stForm"] {
            background: linear-gradient(-45deg, rgba(225, 29, 72, 0.04), rgba(244, 63, 94, 0.08), rgba(225, 29, 72, 0.04), rgba(251, 113, 133, 0.08)) !important;
            border-color: rgba(225, 29, 72, 0.2) !important;
        }
        [data-testid="stForm"]:hover {
            box-shadow: 0 30px 60px rgba(225, 29, 72, 0.15) !important;
            border-color: rgba(225, 29, 72, 0.4) !important;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<h2 class='animated-element' style='color: #e11d48;'><i class='bi bi-receipt'></i> Record Transaction</h2>", unsafe_allow_html=True)
    st.markdown("<p style='opacity: 0.7; margin-bottom: 24px;' class='animated-element'>Enter the specific details of your recent financial transaction.</p>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        with st.form("add_expense_form", clear_on_submit=True):
            st.markdown("<h3 style='text-align: center; font-weight: 600; margin-bottom: 20px;'><i class='bi bi-tags' style='color: #e11d48;'></i> Expense Details</h3>", unsafe_allow_html=True)
            
            amount = st.number_input("Transaction Amount (₹)", min_value=0.01, step=1.0, format="%.2f")
            category = st.selectbox("Classification", CATEGORIES)
            expense_date = st.date_input("Transaction Date", value=date.today())
            description = st.text_input("Context", placeholder="e.g., Grocery shopping at Walmart")

            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button("Submit Record", use_container_width=True, type="primary")
            
            if submitted:
                add_expense(user_id, amount, category, description, str(expense_date))
                st.success("Record successfully secured in the database.")

def show_expenses_analyzer(user_id):
    st.markdown("""
        <style>
        [data-testid="stForm"] {
            background: linear-gradient(-45deg, rgba(139,92,246,0.04), rgba(167,139,250,0.08), rgba(139,92,246,0.04), rgba(196,181,253,0.08)) !important;
            border-color: rgba(139,92,246,0.2) !important;
        }
        [data-testid="stForm"]:hover {
            box-shadow: 0 30px 60px rgba(139,92,246,0.15) !important;
            border-color: rgba(139,92,246,0.4) !important;
        }
        .metric-card { border-top: 3px solid #8b5cf6; }
        .metric-icon { color: #8b5cf6; background-color: rgba(139, 92, 246, 0.1); }
        </style>
    """, unsafe_allow_html=True)
    st.markdown("<h2 class='animated-element' style='color: #8b5cf6;'><i class='bi bi-bar-chart-fill'></i> Data Analyzer</h2>", unsafe_allow_html=True)
    st.markdown("<p style='opacity: 0.7; margin-bottom: 24px;' class='animated-element'>Filter and query specific segments of your financial data.</p>", unsafe_allow_html=True)

    with st.container():
        col1, col2, col3 = st.columns(3)
        with col1:
            category_filter = st.selectbox("Filter by Classification", ["All"] + CATEGORIES)
        with col2:
            start_date = st.date_input("Start Boundary", value=None)
        with col3:
            end_date = st.date_input("End Boundary", value=None)
        st.markdown("<br>", unsafe_allow_html=True)

    df = get_expenses_df(
        user_id,
        category=category_filter,
        start_date=start_date if start_date else None,
        end_date=end_date if end_date else None
    )

    if not df.empty:
        total_filtered = df['amount'].sum()
        avg_daily, avg_weekly, highest_row, span_days = compute_analysis(df)
        
        col_x, col_y, col_z = st.columns(3)
        with col_x:
            render_metric("Filtered Total", f"₹{total_filtered:,.2f}", "bi-funnel")
        with col_y:
            render_metric("Daily Average", f"₹{avg_daily:,.2f}", "bi-calendar-day")
        with col_z:
            if highest_row is not None:
                render_metric("Peak Transaction", f"₹{highest_row['amount']:,.2f}", "bi-graph-up-arrow")

        st.markdown("<hr>", unsafe_allow_html=True)
        
        st.markdown("<h3 class='animated-element'>Activity Heatmap</h3>", unsafe_allow_html=True)
        st.markdown("<p style='opacity: 0.7;'>Visualize your daily spending intensity over time.</p>", unsafe_allow_html=True)
        render_calendar_heatmap(df)
        
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("<h3 class='animated-element'>Transaction Ledger</h3>", unsafe_allow_html=True)
        
        display_df = df[['id', 'expense_date', 'category', 'description', 'amount']].copy()
        display_df.columns = ['ID', 'Date', 'Category', 'Description', 'Amount (₹)']
        st.dataframe(display_df.drop(columns=['ID']), use_container_width=True, hide_index=True)

        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("Edit / Delete Records"):
            st.markdown("<p style='opacity: 0.7;'>Select a transaction to update its details or permanently remove it.</p>", unsafe_allow_html=True)
            options = {
                f"ID:{row.id} | {row.expense_date} | {row.category} | ₹{row.amount:.2f}"
                f"{' | ' + row.description if row.description else ''}": row
                for row in df.itertuples()
            }
            choice = st.selectbox("Target Record", list(options.keys()))
            if choice:
                selected_row = options[choice]
                
                with st.form("edit_expense_form"):
                    edit_amount = st.number_input("Amount (₹)", min_value=0.01, step=1.0, value=float(selected_row.amount))
                    edit_cat_index = CATEGORIES.index(selected_row.category) if selected_row.category in CATEGORIES else 0
                    edit_category = st.selectbox("Classification", CATEGORIES, index=edit_cat_index)
                    edit_date = st.date_input("Date", value=datetime.strptime(selected_row.expense_date, '%Y-%m-%d').date())
                    edit_desc = st.text_input("Context", value=selected_row.description if selected_row.description else "")
                    
                    col_u, col_d = st.columns(2)
                    with col_u:
                        update_submitted = st.form_submit_button("Update Record", use_container_width=True)
                    with col_d:
                        delete_submitted = st.form_submit_button("Delete Record", type="primary", use_container_width=True)
                        
                    if update_submitted:
                        update_expense(selected_row.id, user_id, edit_amount, edit_category, edit_desc, str(edit_date))
                        st.success("Record successfully updated.")
                        st.rerun()
                    if delete_submitted:
                        delete_expense(selected_row.id, user_id)
                        st.success("Record permanently deleted.")
                        st.rerun()
            
            st.markdown("<hr style='border-color: rgba(225, 29, 72, 0.2); margin-top: 20px; margin-bottom: 20px;'>", unsafe_allow_html=True)
            st.markdown("<p style='color: #e11d48; font-weight: 600;'>Danger Zone - Bulk Action</p>", unsafe_allow_html=True)
            if st.button("Delete ALL Records", type="primary", use_container_width=True):
                delete_all_expenses(user_id)
                st.success("All records have been permanently deleted.")
                st.rerun()
    else:
        st.info("No matching records found for the specified criteria.")

def show_import_data(user_id):
    st.markdown("""
        <style>
        .uploadedFileName { color: #0ea5e9 !important; }
        </style>
    """, unsafe_allow_html=True)
    st.markdown("<h2 class='animated-element' style='color: #0ea5e9;'><i class='bi bi-cloud-arrow-up-fill'></i> Data Import</h2>", unsafe_allow_html=True)
    st.markdown("<p style='opacity: 0.7; margin-bottom: 24px;' class='animated-element'>Upload structured files to batch import financial records. Map your columns below.</p>", unsafe_allow_html=True)

    uploaded_file = st.file_uploader("Select Payload (CSV or Excel)", type=['csv', 'xlsx', 'xls'])

    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            
            dedup_cols = []
            seen = {}
            for c in df.columns:
                c_str = str(c)
                if c_str in seen:
                    seen[c_str] += 1
                    dedup_cols.append(f"{c_str}_{seen[c_str]}")
                else:
                    seen[c_str] = 0
                    dedup_cols.append(c_str)
            df.columns = dedup_cols
            
            file_cols = list(df.columns)
            
            st.markdown("### 🛠️ Map Your Data")
            st.markdown("Select which columns from your file match the required data fields.")
            
            def_date_idx = next((i for i, c in enumerate(file_cols) if 'date' in c.lower()), 0)
            def_cat_idx = next((i for i, c in enumerate(file_cols) if 'cat' in c.lower() or 'class' in c.lower()), 0)
            def_amt_idx = next((i for i, c in enumerate(file_cols) if 'amount' in c.lower() or 'cost' in c.lower() or 'price' in c.lower() or 'val' in c.lower()), 0)
            
            has_desc = next((c for c in file_cols if 'desc' in c.lower() or 'note' in c.lower()), None)
            def_desc_idx = next((i for i, c in enumerate(file_cols) if 'desc' in c.lower() or 'note' in c.lower()), 0)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                date_col = st.selectbox("Date Column (Required)", file_cols, index=def_date_idx)
            with col2:
                cat_col = st.selectbox("Category Column (Required)", file_cols, index=def_cat_idx)
            with col3:
                amt_col = st.selectbox("Amount Column (Required)", file_cols, index=def_amt_idx)
            with col4:
                desc_options = ["None"] + file_cols
                adjusted_desc_idx = def_desc_idx + 1 if has_desc else 0
                desc_col_selection = st.selectbox("Description (Optional)", desc_options, index=adjusted_desc_idx)

            st.write(f"Detected {len(df)} records. Previewing your selection:")
            preview_cols = [date_col, cat_col, amt_col]
            if desc_col_selection != "None":
                preview_cols.append(desc_col_selection)
            st.dataframe(df[preview_cols].head(), use_container_width=True)

            if st.button("Execute Import", type="primary"):
                success_count = 0
                error_count = 0
                for _, row in df.iterrows():
                    try:
                        amt = float(row[amt_col])
                        cat = str(row[cat_col]).strip()
                        if cat not in CATEGORIES:
                            cat = "Other"
                            
                        dt = pd.to_datetime(row[date_col]).strftime('%Y-%m-%d')
                        
                        desc = ""
                        if desc_col_selection != "None":
                            desc = str(row[desc_col_selection]).strip()
                        
                        add_expense(user_id, amt, cat, desc, dt)
                        success_count += 1
                    except Exception as e:
                        error_count += 1
                        
                if success_count > 0:
                    st.success(f"Successfully processed {success_count} records.")
                if error_count > 0:
                    st.warning(f"Failed to process {error_count} records due to formatting conflicts. Check data format.")

        except Exception as e:
            st.error(f"System error processing payload: {e}")

def show_export(user_id):
    st.markdown("<h2 class='animated-element' style='color: #f59e0b;'><i class='bi bi-cloud-arrow-down-fill'></i> Data Export</h2>", unsafe_allow_html=True)
    st.markdown("<p style='opacity: 0.7; margin-bottom: 24px;' class='animated-element'>Extract your financial data for external processing or secure backup.</p>", unsafe_allow_html=True)
    
    df = get_expenses_df(user_id)

    if df.empty:
        st.info("Database is empty. No data available for extraction.")
        return

    export_df = df[['expense_date', 'category', 'amount', 'description']].copy()
    export_df.columns = ['Date', 'Category', 'Amount', 'Description']

    st.dataframe(export_df, use_container_width=True, hide_index=True)

    csv_data = export_df.to_csv(index=False).encode('utf-8')
    
    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
        export_df.to_excel(writer, index=False, sheet_name='Ledger')
    excel_data = excel_buffer.getvalue()

    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="Extract as CSV",
            data=csv_data,
            file_name="financial_export.csv",
            mime="text/csv",
            use_container_width=True
        )
    with col2:
        st.download_button(
            label="Extract as Excel",
            data=excel_data,
            file_name="financial_export.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True
        )

# --------------------------------------------------------------------------
# Main Flow
# --------------------------------------------------------------------------
def main():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    init_db()

    if st.session_state.user is None:
        show_auth_screen()
        return

    user = st.session_state.user

    with st.sidebar:
        # Premium Animated Profile Avatar
        st.markdown(f"""
            <div class="sidebar-user-container">
                <div class="avatar-wrapper">
                    <div class="sidebar-avatar-circle">
                        {user['username']}
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Professional Option Menu
        page = option_menu(
            menu_title=None,
            options=["Dashboard", "Record Transaction", "Data Analyzer", "Import Data", "Export Data"],
            icons=["grid-1x2", "plus-square", "graph-up", "cloud-upload", "cloud-download"],
            menu_icon="cast",
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "transparent"},
                "icon": {"color": "var(--text-color)", "font-size": "1rem"},
                "nav-link": {
                    "font-size": "0.95rem", "text-align": "left", "margin": "4px 0", 
                    "font-family": "Inter, sans-serif", "--hover-color": "rgba(128,128,128,0.1)"
                },
                "nav-link-selected": {"background-color": "var(--primary-color)", "font-weight": "500"},
            }
        )
        
        st.markdown("<hr style='margin:16px 0; border-color:rgba(128,128,128,0.2)'>", unsafe_allow_html=True)
        if st.button("Secure Sign Out", use_container_width=True):
            logout()
            st.rerun()

    if page == "Dashboard":
        show_dashboard(user['id'])
    elif page == "Record Transaction":
        show_add_expense(user['id'])
    elif page == "Data Analyzer":
        show_expenses_analyzer(user['id'])
    elif page == "Import Data":
        show_import_data(user['id'])
    elif page == "Export Data":
        show_export(user['id'])

if __name__ == "__main__":
    main()
