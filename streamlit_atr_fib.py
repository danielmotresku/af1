import streamlit as st
import yfinance as yf
import pandas as pd

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="ATR + Fib Calculator", page_icon="📈", layout="wide")

st.markdown("""
<style>
    body, .stApp { background-color: #0d0d0d; color: #f0f0f0; }
    .block-container { padding-top: 2rem; }

    h1 { font-family: 'Courier New', monospace; text-align: center; color: #f0f0f0; letter-spacing: 4px; }
    .subtitle { font-family: 'Courier New', monospace; text-align: center; color: #555; font-size: 13px; margin-top: -16px; margin-bottom: 24px; }

    .divider { border: none; border-top: 1px solid #222; margin: 16px 0; }

    .result-box {
        background: #1a1a1a;
        border-radius: 8px;
        padding: 16px 20px;
        margin-bottom: 12px;
        font-family: 'Courier New', monospace;
    }
    .result-label { color: #555; font-size: 11px; letter-spacing: 2px; margin-bottom: 4px; }
    .result-value { font-size: 22px; font-weight: bold; }

    .fib-box {
        background: #111;
        border-radius: 8px;
        padding: 20px;
        height: 100%;
    }
    .fib-title { font-family: 'Courier New', monospace; font-size: 13px; font-weight: bold; letter-spacing: 2px; margin-bottom: 4px; }
    .fib-subtitle { font-family: 'Courier New', monospace; color: #444; font-size: 10px; margin-bottom: 16px; }
    .fib-row { display: flex; justify-content: space-between; font-family: 'Courier New', monospace; padding: 10px 0; border-bottom: 1px solid #1e1e1e; }
    .fib-ratio { font-size: 12px; }
    .fib-value { font-size: 18px; font-weight: bold; }

    .stTextInput > div > div > input {
        background-color: #1a1a1a !important;
        color: #f0f0f0 !important;
        border: 1px solid #333 !important;
        border-radius: 6px !important;
        font-family: 'Courier New', monospace !important;
        font-size: 18px !important;
        text-align: center !important;
    }
    .stNumberInput > div > div > input {
        background-color: #1a1a1a !important;
        color: #ffcc00 !important;
        border: 1px solid #444 !important;
        border-radius: 6px !important;
        font-family: 'Courier New', monospace !important;
        font-size: 18px !important;
        text-align: center !important;
    }
    .stButton > button {
        background-color: #f0f0f0 !important;
        color: #0d0d0d !important;
        font-family: 'Courier New', monospace !important;
        font-weight: bold !important;
        letter-spacing: 2px !important;
        border: none !important;
        border-radius: 6px !important;
        width: 100% !important;
        padding: 12px !important;
    }
    .stButton > button:hover { background-color: #ccc !important; }
</style>
""", unsafe_allow_html=True)

EXT_RATIOS = [1.618, 2.618]
EXT_COLORS = {1.618: "#7ec8ff", 2.618: "#ff6ec7"}

# ── Functions ─────────────────────────────────────────────────────────────────
def calculate_atr(df, period=14):
    high  = df['High']
    low   = df['Low']
    close = df['Close']
    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low  - prev_close).abs()
    ], axis=1).max(axis=1)
    return float(tr.rolling(window=period).mean().iloc[-1])

def fib_extensions_up(swing_low, swing_high):
    rng = swing_high - swing_low
    return {ratio: swing_high + rng * (ratio - 1.0) for ratio in EXT_RATIOS}

def fib_extensions_dn(swing_low, swing_high):
    rng = swing_high - swing_low
    return {ratio: swing_low - rng * (ratio - 1.0) for ratio in EXT_RATIOS}

def result_card(label, value, color="#f0f0f0"):
    st.markdown(f"""
    <div class="result-box">
        <div class="result-label">{label}</div>
        <div class="result-value" style="color:{color}">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def fib_card(title, subtitle, levels):
    rows_html = ""
    for ratio, value in levels.items():
        color = EXT_COLORS[ratio]
        rows_html += f"""
        <div class="fib-row">
            <span class="fib-ratio" style="color:{color}">{ratio:.3f}</span>
            <span class="fib-value" style="color:{color}">${value:.2f}</span>
        </div>"""
    st.markdown(f"""
    <div class="fib-box">
        <div class="fib-title">{title}</div>
        <div class="fib-subtitle">{subtitle}</div>
        <hr class="divider">
        {rows_html}
    </div>
    """, unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "atr" not in st.session_state:
    st.session_state.atr   = None
if "price" not in st.session_state:
    st.session_state.price = None

# ── UI ────────────────────────────────────────────────────────────────────────
st.markdown("<h1>ATR + FIB EXTENSIONS</h1>", unsafe_allow_html=True)
st.markdown('<p class="subtitle">1 Year Daily &nbsp;•&nbsp; 14-Period ATR &nbsp;•&nbsp; Extension Levels Only</p>', unsafe_allow_html=True)
st.markdown('<hr class="divider">', unsafe_allow_html=True)

col_input, col_results = st.columns([1, 1.6])

with col_input:
    ticker = st.text_input("TICKER SYMBOL", placeholder="e.g. CHWY", label_visibility="visible").strip().upper()

    if st.button("FETCH & CALCULATE"):
        if not ticker:
            st.error("Enter a ticker symbol")
        else:
            with st.spinner("Fetching data..."):
                try:
                    data = yf.download(ticker, period="1y", interval="1d",
                                       progress=False, auto_adjust=True)
                    if data.empty:
                        st.error("Ticker not found")
                    else:
                        if isinstance(data.columns, pd.MultiIndex):
                            data.columns = data.columns.get_level_values(0)
                        st.session_state.price = float(data['Close'].iloc[-1])
                        st.session_state.atr   = calculate_atr(data)
                        st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    if st.session_state.atr is not None:
        st.markdown("<br>", unsafe_allow_html=True)
        override = st.number_input(
            "OVERRIDE PRICE",
            value=float(st.session_state.price),
            step=0.01,
            format="%.2f"
        )
        if override != st.session_state.price:
            st.session_state.price = override
            st.rerun()

with col_results:
    if st.session_state.atr is not None:
        price = st.session_state.price
        atr   = st.session_state.atr
        upper = price + atr
        lower = price - atr

        r1, r2, r3, r4 = st.columns(2), st.columns(2), st.columns(2), st.columns(2)

        c1, c2 = st.columns(2)
        with c1:
            result_card("CURRENT PRICE", f"${price:.2f}")
            result_card("UPPER RANGE",   f"${upper:.2f}", "#00ff88")
        with c2:
            result_card("14-DAY ATR",  f"${atr:.2f}")
            result_card("LOWER RANGE", f"${lower:.2f}", "#ff4d4d")
    else:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown('<p style="color:#333; font-family:\'Courier New\'; text-align:center;">Enter a ticker and fetch to see results</p>', unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

if st.session_state.atr is not None:
    price = st.session_state.price
    atr   = st.session_state.atr
    upper = price + atr
    lower = price - atr

    ext_up = fib_extensions_up(lower, price)
    ext_dn = fib_extensions_dn(price, upper)

    fib_col1, fib_col2 = st.columns(2)
    with fib_col1:
        fib_card("⬆  UPSIDE EXTENSIONS",
                 "Low = Lower Range  |  High = Current Price",
                 ext_up)
    with fib_col2:
        fib_card("⬇  DOWNSIDE EXTENSIONS",
                 "Low = Current Price  |  High = Upper Range",
                 ext_dn)
