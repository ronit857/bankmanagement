import json
import random
import string
from pathlib import Path
import streamlit as st

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NeoBank",
    page_icon="🏦",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    --bg:        #0c0f1a;
    --surface:   #131726;
    --border:    #1e2436;
    --accent:    #4f8ef7;
    --accent2:   #a78bfa;
    --success:   #34d399;
    --danger:    #f87171;
    --text:      #e8eaf0;
    --muted:     #7b82a0;
    --card-bg:   #171c2e;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

/* hero header */
.hero {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
}
.hero h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 3rem;
    letter-spacing: -0.02em;
    margin: 0;
    background: linear-gradient(135deg, #4f8ef7 0%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero p {
    color: var(--muted);
    font-size: 1rem;
    margin-top: .4rem;
}

/* cards */
.card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.2rem;
}
.card-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.25rem;
    color: var(--accent2);
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: .5rem;
}

/* balance pill */
.balance-pill {
    display: inline-block;
    background: linear-gradient(135deg, #1a2540 0%, #1c1f36 100%);
    border: 1px solid var(--accent);
    border-radius: 50px;
    padding: .35rem 1.1rem;
    font-size: 1.4rem;
    font-weight: 600;
    color: var(--accent);
    letter-spacing: .02em;
}

/* stat row */
.stat-row {
    display: flex;
    gap: 1rem;
    flex-wrap: wrap;
    margin-top: .8rem;
}
.stat-item {
    flex: 1;
    min-width: 120px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: .7rem 1rem;
}
.stat-label { font-size: .73rem; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }
.stat-value { font-size: 1rem; font-weight: 600; margin-top: .2rem; }

/* alert boxes */
.alert-success {
    background: rgba(52,211,153,.12);
    border: 1px solid rgba(52,211,153,.35);
    border-radius: 10px;
    padding: .75rem 1rem;
    color: var(--success);
    font-weight: 500;
}
.alert-error {
    background: rgba(248,113,113,.12);
    border: 1px solid rgba(248,113,113,.35);
    border-radius: 10px;
    padding: .75rem 1rem;
    color: var(--danger);
    font-weight: 500;
}
.alert-info {
    background: rgba(79,142,247,.10);
    border: 1px solid rgba(79,142,247,.30);
    border-radius: 10px;
    padding: .75rem 1rem;
    color: var(--accent);
    font-size: .9rem;
}

/* nav tabs custom */
.nav-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: .5rem;
    margin-bottom: 1.6rem;
}
.nav-btn {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: .7rem .4rem;
    text-align: center;
    cursor: pointer;
    font-size: .82rem;
    color: var(--muted);
    transition: all .18s;
}
.nav-btn:hover { border-color: var(--accent); color: var(--text); }
.nav-btn.active { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 600; }

/* streamlit overrides */
.stTextInput > div > div > input,
.stNumberInput > div > div > input {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(79,142,247,.2) !important;
}
label { color: var(--muted) !important; font-size: .85rem !important; }

div.stButton > button {
    background: linear-gradient(135deg, #4f8ef7, #a78bfa) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: .55rem 1.8rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: .9rem !important;
    transition: opacity .18s !important;
    width: 100% !important;
}
div.stButton > button:hover { opacity: .88 !important; }

div[data-testid="stSelectbox"] > div > div {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
}

/* divider */
hr { border-color: var(--border) !important; margin: 1.2rem 0 !important; }

/* hide streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Database helpers ────────────────────────────────────────────────────────────
DB = "neobank_database.json"

def load_data():
    if Path(DB).exists():
        with open(DB) as f:
            return json.loads(f.read())
    return []

def save_data(data):
    with open(DB, "w") as f:
        f.write(json.dumps(data, indent=2))

def generate_account():
    chars = random.choices(string.ascii_uppercase, k=4) + random.choices(string.digits, k=8)
    random.shuffle(chars)
    return "NB-" + "".join(chars[:8]).upper()

def find_user(data, accno, pin):
    matches = [u for u in data if u["account_no"] == accno and u["pin"] == pin]
    return matches[0] if matches else None

# ── State init ──────────────────────────────────────────────────────────────────
if "data" not in st.session_state:
    st.session_state.data = load_data()
if "page" not in st.session_state:
    st.session_state.page = "Create Account"
if "msg" not in st.session_state:
    st.session_state.msg = None   # (type, text)

def set_page(p):
    st.session_state.page = p
    st.session_state.msg = None

def alert(kind, text):
    st.session_state.msg = (kind, text)

# ── Hero ────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>NeoBank</h1>
  <p>Simple. Secure. Modern banking.</p>
</div>
""", unsafe_allow_html=True)

# ── Navigation ──────────────────────────────────────────────────────────────────
pages = [
    ("🆕", "Create Account"),
    ("💰", "Deposit"),
    ("💸", "Withdraw"),
    ("👤", "My Account"),
    ("✏️",  "Update Details"),
    ("🗑️",  "Close Account"),
]

cols = st.columns(len(pages))
for col, (icon, label) in zip(cols, pages):
    with col:
        if st.button(f"{icon}\n{label}", key=f"nav_{label}"):
            set_page(label)

# active page indicator
st.markdown(f"""
<div style="text-align:center; margin: .2rem 0 1.4rem;">
  <span style="background:var(--accent);color:#fff;border-radius:20px;
               padding:.25rem .9rem;font-size:.8rem;font-weight:600;">
    {st.session_state.page}
  </span>
</div>
""", unsafe_allow_html=True)

# ── Message banner ──────────────────────────────────────────────────────────────
if st.session_state.msg:
    kind, text = st.session_state.msg
    cls = "alert-success" if kind == "success" else ("alert-error" if kind == "error" else "alert-info")
    icon = "✅" if kind == "success" else ("❌" if kind == "error" else "ℹ️")
    st.markdown(f'<div class="{cls}">{icon} {text}</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

# ── Pages ───────────────────────────────────────────────────────────────────────
page = st.session_state.page

# ── CREATE ACCOUNT ──────────────────────────────────────────────────────────────
if page == "Create Account":
    st.markdown('<div class="card"><div class="card-title">🆕 Open a New Account</div>', unsafe_allow_html=True)
    with st.form("create_form"):
        name  = st.text_input("Full Name")
        age   = st.number_input("Age", min_value=0, max_value=120, step=1)
        email = st.text_input("Email Address")
        pin   = st.text_input("4-Digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Open Account")
    st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        if not all([name, email, pin]):
            alert("error", "Please fill in all fields.")
        elif int(age) < 12:
            alert("error", "Minimum age to open an account is 12.")
        elif not pin.isdigit() or len(pin) != 4:
            alert("error", "PIN must be exactly 4 digits.")
        else:
            accno = generate_account()
            st.session_state.data.append({
                "name": name,
                "age": int(age),
                "email": email,
                "account_no": accno,
                "pin": int(pin),
                "balance": 0
            })
            save_data(st.session_state.data)
            st.markdown(f"""
            <div class="alert-success">✅ Account created successfully!</div>
            <div class="card" style="margin-top:1rem;">
              <div class="card-title">🎉 Welcome, {name}!</div>
              <div class="stat-row">
                <div class="stat-item"><div class="stat-label">Account Number</div>
                  <div class="stat-value" style="color:var(--accent);font-family:monospace;">{accno}</div></div>
                <div class="stat-item"><div class="stat-label">Opening Balance</div>
                  <div class="stat-value" style="color:var(--success);">₹0.00</div></div>
              </div>
              <p style="color:var(--muted);font-size:.82rem;margin-top:.8rem;">
                📌 Save your account number — you'll need it for all transactions.
              </p>
            </div>
            """, unsafe_allow_html=True)

# ── DEPOSIT ─────────────────────────────────────────────────────────────────────
elif page == "Deposit":
    st.markdown('<div class="card"><div class="card-title">💰 Deposit Money</div>', unsafe_allow_html=True)
    with st.form("deposit_form"):
        accno  = st.text_input("Account Number")
        pin    = st.text_input("PIN", type="password", max_chars=4)
        amount = st.number_input("Amount (₹)", min_value=1, step=100)
        submitted = st.form_submit_button("Deposit")
    st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        user = find_user(st.session_state.data, accno.strip(), int(pin) if pin.isdigit() else -1)
        if not user:
            alert("error", "Invalid account number or PIN.")
        elif amount <= 0:
            alert("error", "Enter a valid amount.")
        else:
            user["balance"] += amount
            save_data(st.session_state.data)
            st.markdown(f"""
            <div class="alert-success">✅ ₹{amount:,.2f} deposited successfully.</div>
            <div class="card" style="margin-top:1rem;">
              <div class="stat-row">
                <div class="stat-item"><div class="stat-label">Account Holder</div>
                  <div class="stat-value">{user['name']}</div></div>
                <div class="stat-item"><div class="stat-label">New Balance</div>
                  <div class="stat-value" style="color:var(--success);">₹{user['balance']:,.2f}</div></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

# ── WITHDRAW ────────────────────────────────────────────────────────────────────
elif page == "Withdraw":
    st.markdown('<div class="card"><div class="card-title">💸 Withdraw Money</div>', unsafe_allow_html=True)
    with st.form("withdraw_form"):
        accno  = st.text_input("Account Number")
        pin    = st.text_input("PIN", type="password", max_chars=4)
        amount = st.number_input("Amount (₹)", min_value=1, step=100)
        submitted = st.form_submit_button("Withdraw")
    st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        user = find_user(st.session_state.data, accno.strip(), int(pin) if pin.isdigit() else -1)
        if not user:
            alert("error", "Invalid account number or PIN.")
        elif amount > user["balance"]:
            alert("error", f"Insufficient balance. Available: ₹{user['balance']:,.2f}")
        else:
            user["balance"] -= amount
            save_data(st.session_state.data)
            st.markdown(f"""
            <div class="alert-success">✅ ₹{amount:,.2f} withdrawn successfully.</div>
            <div class="card" style="margin-top:1rem;">
              <div class="stat-row">
                <div class="stat-item"><div class="stat-label">Account Holder</div>
                  <div class="stat-value">{user['name']}</div></div>
                <div class="stat-item"><div class="stat-label">Remaining Balance</div>
                  <div class="stat-value" style="color:var(--accent);">₹{user['balance']:,.2f}</div></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

# ── MY ACCOUNT ──────────────────────────────────────────────────────────────────
elif page == "My Account":
    st.markdown('<div class="card"><div class="card-title">👤 Account Details</div>', unsafe_allow_html=True)
    with st.form("details_form"):
        accno = st.text_input("Account Number")
        pin   = st.text_input("PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("View Details")
    st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        user = find_user(st.session_state.data, accno.strip(), int(pin) if pin.isdigit() else -1)
        if not user:
            alert("error", "Invalid account number or PIN.")
        else:
            st.markdown(f"""
            <div class="card">
              <div class="card-title">🏦 {user['name']}</div>
              <div style="margin-bottom:1rem;">
                <span class="balance-pill">₹{user['balance']:,.2f}</span>
                <span style="color:var(--muted);font-size:.8rem;margin-left:.6rem;">Available Balance</span>
              </div>
              <div class="stat-row">
                <div class="stat-item">
                  <div class="stat-label">Account No.</div>
                  <div class="stat-value" style="font-family:monospace;color:var(--accent);font-size:.9rem;">{user['account_no']}</div>
                </div>
                <div class="stat-item">
                  <div class="stat-label">Age</div>
                  <div class="stat-value">{user['age']} yrs</div>
                </div>
                <div class="stat-item">
                  <div class="stat-label">Email</div>
                  <div class="stat-value" style="font-size:.85rem;word-break:break-all;">{user['email']}</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

# ── UPDATE DETAILS ──────────────────────────────────────────────────────────────
elif page == "Update Details":
    st.markdown('<div class="card"><div class="card-title">✏️ Update Account Details</div>', unsafe_allow_html=True)
    st.markdown('<div class="alert-info">ℹ️ Leave a field blank to keep its current value.</div><br>', unsafe_allow_html=True)
    with st.form("update_form"):
        accno     = st.text_input("Account Number")
        pin       = st.text_input("Current PIN", type="password", max_chars=4)
        new_name  = st.text_input("New Name (optional)")
        new_email = st.text_input("New Email (optional)")
        new_pin   = st.text_input("New PIN (optional)", type="password", max_chars=4)
        submitted = st.form_submit_button("Save Changes")
    st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        user = find_user(st.session_state.data, accno.strip(), int(pin) if pin.isdigit() else -1)
        if not user:
            alert("error", "Invalid account number or PIN.")
        else:
            changed = []
            if new_name.strip():
                user["name"] = new_name.strip(); changed.append("name")
            if new_email.strip():
                user["email"] = new_email.strip(); changed.append("email")
            if new_pin.strip():
                if not new_pin.isdigit() or len(new_pin) != 4:
                    alert("error", "New PIN must be exactly 4 digits.")
                    st.stop()
                user["pin"] = int(new_pin); changed.append("PIN")
            save_data(st.session_state.data)
            if changed:
                alert("success", f"Updated: {', '.join(changed)} — changes saved.")
            else:
                alert("info", "No changes were made.")

# ── CLOSE ACCOUNT ───────────────────────────────────────────────────────────────
elif page == "Close Account":
    st.markdown('<div class="card"><div class="card-title">🗑️ Close Account</div>', unsafe_allow_html=True)
    st.markdown('<div class="alert-error">⚠️ This action is permanent and cannot be undone.</div><br>', unsafe_allow_html=True)
    with st.form("delete_form"):
        accno   = st.text_input("Account Number")
        pin     = st.text_input("PIN", type="password", max_chars=4)
        confirm = st.checkbox("I understand this will permanently delete my account.")
        submitted = st.form_submit_button("Close Account")
    st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        user = find_user(st.session_state.data, accno.strip(), int(pin) if pin.isdigit() else -1)
        if not user:
            alert("error", "Invalid account number or PIN.")
        elif not confirm:
            alert("error", "Please confirm by checking the checkbox.")
        else:
            name = user["name"]
            st.session_state.data.remove(user)
            save_data(st.session_state.data)
            st.markdown(f"""
            <div class="alert-success">
              ✅ Account for <strong>{name}</strong> has been permanently closed.
            </div>
            """, unsafe_allow_html=True)

# ── Footer ──────────────────────────────────────────────────────────────────────
st.markdown("<br><hr>", unsafe_allow_html=True)
total_accounts = len(st.session_state.data)
total_balance  = sum(u["balance"] for u in st.session_state.data)
st.markdown(f"""
<div style="display:flex;justify-content:center;gap:2rem;padding:.5rem 0 1rem;flex-wrap:wrap;">
  <div style="text-align:center;">
    <div style="color:var(--muted);font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;">Total Accounts</div>
    <div style="font-size:1.2rem;font-weight:700;color:var(--accent2);">{total_accounts}</div>
  </div>
  <div style="text-align:center;">
    <div style="color:var(--muted);font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;">Total Deposits</div>
    <div style="font-size:1.2rem;font-weight:700;color:var(--success);">₹{total_balance:,.2f}</div>
  </div>
</div>
<div style="text-align:center;color:var(--muted);font-size:.72rem;padding-bottom:.5rem;">
  NeoBank · Built with Streamlit
</div>
""", unsafe_allow_html=True)