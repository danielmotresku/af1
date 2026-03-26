import tkinter as tk
from tkinter import font
import threading
import yfinance as yf
import pandas as pd

EXT_RATIOS = [1.618, 2.618]

EXT_COLORS = {
    1.618: "#7ec8ff",
    2.618: "#ff6ec7",
}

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
    """Project extensions BELOW the swing low."""
    rng = swing_high - swing_low
    return {ratio: swing_low - rng * (ratio - 1.0) for ratio in EXT_RATIOS}

def fetch_and_calculate():
    ticker = ticker_entry.get().strip().upper()
    if not ticker:
        show_error("Enter a ticker symbol")
        return
    set_loading(True)

    def run():
        try:
            data = yf.download(ticker, period="1y", interval="1d",
                               progress=False, auto_adjust=True)
            if data.empty:
                root.after(0, lambda: show_error("Ticker not found"))
                return
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)

            price = float(data['Close'].iloc[-1])
            atr   = calculate_atr(data)
            upper = price + atr
            lower = price - atr

            ext_up = fib_extensions_up(lower, price)
            ext_dn = fib_extensions_dn(price, upper)

            root.after(0, lambda: show_results(price, atr, upper, lower, ext_up, ext_dn))
        except Exception as e:
            root.after(0, lambda: show_error(f"Error: {str(e)}"))

    threading.Thread(target=run, daemon=True).start()

def show_results(price, atr, upper, lower, ext_up, ext_dn):
    set_loading(False)
    price_val.config(text=f"${price:.2f}", fg="#f0f0f0")
    atr_val.config(  text=f"${atr:.2f}",   fg="#f0f0f0")
    upper_val.config(text=f"${upper:.2f}", fg="#00ff88")
    lower_val.config(text=f"${lower:.2f}", fg="#ff4d4d")

    for ratio, lbl in up_labels.items():
        lbl.config(text=f"${ext_up[ratio]:.2f}", fg=EXT_COLORS[ratio])

    for ratio, lbl in dn_labels.items():
        lbl.config(text=f"${ext_dn[ratio]:.2f}", fg=EXT_COLORS[ratio])

def show_error(msg):
    set_loading(False)
    for w in [price_val, atr_val, upper_val, lower_val]:
        w.config(text="—", fg="#555")
    for lbl in list(up_labels.values()) + list(dn_labels.values()):
        lbl.config(text="—", fg="#555")
    lower_val.config(text=msg, fg="#ff4d4d")

def set_loading(state):
    if state:
        fetch_btn.config(text="FETCHING...", state="disabled", bg="#333", fg="#888")
    else:
        fetch_btn.config(text="FETCH & CALCULATE", state="normal", bg="#f0f0f0", fg="#0d0d0d")

def clear():
    ticker_entry.delete(0, tk.END)
    for w in [price_val, atr_val, upper_val, lower_val]:
        w.config(text="—", fg="#555")
    for lbl in list(up_labels.values()) + list(dn_labels.values()):
        lbl.config(text="—", fg="#555")

# ── Window ────────────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("ATR + Fib Extension Calculator")
root.geometry("860x580")
root.resizable(False, False)
root.configure(bg="#0d0d0d")

title_font  = font.Font(family="Courier New", size=15, weight="bold")
label_font  = font.Font(family="Courier New", size=9)
entry_font  = font.Font(family="Courier New", size=16, weight="bold")
result_font = font.Font(family="Courier New", size=12, weight="bold")
small_font  = font.Font(family="Courier New", size=8)
head_font   = font.Font(family="Courier New", size=10, weight="bold")

# ── Title ─────────────────────────────────────────────────────────────────────
tk.Label(root, text="ATR + FIB EXTENSIONS", font=title_font,
         bg="#0d0d0d", fg="#f0f0f0").pack(pady=(20, 2))
tk.Label(root, text="1 Year Daily  •  14-Period ATR  •  Extension Levels Only",
         font=small_font, bg="#0d0d0d", fg="#555").pack(pady=(0, 12))
tk.Frame(root, bg="#222", height=1).pack(fill="x", padx=30)

# ── Top row: ticker + ATR results side by side ────────────────────────────────
top_frame = tk.Frame(root, bg="#0d0d0d")
top_frame.pack(pady=16, padx=30, fill="x")

# Left: ticker input + buttons
left_top = tk.Frame(top_frame, bg="#0d0d0d")
left_top.pack(side="left", fill="y", padx=(0, 20))

tk.Label(left_top, text="TICKER SYMBOL", font=label_font,
         bg="#0d0d0d", fg="#888", anchor="w").pack(fill="x")
ticker_entry = tk.Entry(left_top, font=entry_font, bg="#1a1a1a", fg="#f0f0f0",
                         insertbackground="#f0f0f0", relief="flat",
                         highlightthickness=1, highlightbackground="#222",
                         bd=8, justify="center", width=16)
ticker_entry.pack(fill="x", pady=(4, 10), ipady=8)
ticker_entry.bind("<Return>", lambda e: fetch_and_calculate())

btn_frame = tk.Frame(left_top, bg="#0d0d0d")
btn_frame.pack(fill="x")
fetch_btn = tk.Button(btn_frame, text="FETCH & CALCULATE", font=label_font,
                      bg="#f0f0f0", fg="#0d0d0d", relief="flat",
                      activebackground="#ccc", cursor="hand2",
                      command=fetch_and_calculate, pady=8)
fetch_btn.pack(side="left", expand=True, fill="x", padx=(0, 4))
tk.Button(btn_frame, text="CLEAR", font=label_font,
          bg="#1a1a1a", fg="#888", relief="flat",
          activebackground="#222", cursor="hand2",
          command=clear, pady=8).pack(side="left", expand=True, fill="x", padx=(4, 0))

# Right: ATR results
right_top = tk.Frame(top_frame, bg="#0d0d0d")
right_top.pack(side="left", fill="both", expand=True)

def atr_row(parent, label):
    r = tk.Frame(parent, bg="#0d0d0d")
    r.pack(fill="x", pady=5)
    tk.Label(r, text=label, font=label_font, bg="#0d0d0d",
             fg="#555", anchor="w", width=16).pack(side="left")
    v = tk.Label(r, text="—", font=result_font, bg="#0d0d0d", fg="#555", anchor="e")
    v.pack(side="right")
    return v

price_val = atr_row(right_top, "CURRENT PRICE")
atr_val   = atr_row(right_top, "14-DAY ATR")
upper_val = atr_row(right_top, "UPPER RANGE")
lower_val = atr_row(right_top, "LOWER RANGE")

tk.Frame(root, bg="#222", height=1).pack(fill="x", padx=30)

# ── Bottom: two fib columns side by side ──────────────────────────────────────
fib_frame = tk.Frame(root, bg="#0d0d0d")
fib_frame.pack(pady=16, padx=30, fill="both", expand=True)

def fib_column(parent, title, subtitle):
    col = tk.Frame(parent, bg="#0d0d0d")
    col.pack(side="left", fill="both", expand=True, padx=10)

    tk.Label(col, text=title, font=head_font,
             bg="#0d0d0d", fg="#f0f0f0").pack(pady=(0, 2))
    tk.Label(col, text=subtitle, font=small_font,
             bg="#0d0d0d", fg="#555").pack(pady=(0, 10))

    tk.Frame(col, bg="#222", height=1).pack(fill="x", pady=(0, 8))

    labels = {}
    for ratio in EXT_RATIOS:
        r = tk.Frame(col, bg="#0d0d0d")
        r.pack(fill="x", pady=6)
        color = EXT_COLORS[ratio]
        tk.Label(r, text=f"{ratio:.3f}", font=label_font,
                 bg="#0d0d0d", fg=color, width=6, anchor="w").pack(side="left")
        v = tk.Label(r, text="—", font=result_font,
                     bg="#0d0d0d", fg="#555", anchor="e")
        v.pack(side="right")
        labels[ratio] = v
    return labels

up_labels = fib_column(fib_frame,
    "⬆  UPSIDE EXTENSIONS",
    "Low = Current Price  |  High = Upper Range")

# vertical divider
tk.Frame(fib_frame, bg="#222", width=1).pack(side="left", fill="y", padx=5)

dn_labels = fib_column(fib_frame,
    "⬇  DOWNSIDE EXTENSIONS",
    "Low = Lower Range  |  High = Current Price")

root.mainloop()
