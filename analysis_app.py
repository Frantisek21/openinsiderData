"""
Stock Sell/Hold Analysis — powered by Claude AI + yfinance
Professional financial terminal for equity position analysis.
"""

import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Optional, Tuple

# ── Page config (must be first Streamlit call) ──────────────────────────────
st.set_page_config(
    page_title="Equity Analyzer",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Dark financial terminal theme ────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Global */
    html, body, [class*="css"] {
        background-color: #0d1117;
        color: #e6edf3;
        font-family: 'Courier New', monospace;
    }
    .stApp { background-color: #0d1117; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown p {
        color: #8b949e;
        font-size: 0.78rem;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    /* Inputs */
    .stTextInput input, .stNumberInput input, .stTextArea textarea {
        background-color: #21262d !important;
        color: #e6edf3 !important;
        border: 1px solid #30363d !important;
        border-radius: 4px !important;
        font-family: 'Courier New', monospace !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {
        border-color: #388bfd !important;
        box-shadow: 0 0 0 2px rgba(56, 139, 253, 0.15) !important;
    }

    /* Button */
    .stButton > button {
        background-color: #21262d;
        color: #e6edf3;
        border: 1px solid #30363d;
        border-radius: 4px;
        font-family: 'Courier New', monospace;
        font-size: 0.85rem;
        letter-spacing: 0.05em;
        width: 100%;
        padding: 0.6rem 1rem;
        transition: background-color 0.15s;
    }
    .stButton > button:hover {
        background-color: #388bfd;
        border-color: #388bfd;
        color: #ffffff;
    }

    /* Metric tiles */
    [data-testid="metric-container"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 6px;
        padding: 1rem 1.2rem;
    }
    [data-testid="metric-container"] label {
        color: #8b949e !important;
        font-size: 0.7rem !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase !important;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #e6edf3 !important;
        font-size: 1.3rem !important;
        font-weight: 600 !important;
    }

    /* Analysis cards */
    .analysis-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 6px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
    }
    .analysis-card h4 {
        color: #8b949e;
        font-size: 0.7rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 0.8rem;
        border-bottom: 1px solid #30363d;
        padding-bottom: 0.5rem;
    }
    .analysis-card p {
        color: #c9d1d9;
        font-size: 0.9rem;
        line-height: 1.7;
        white-space: pre-wrap;
    }
    .card-sell    { border-left: 3px solid #f85149; background-color: #1a0d0d; }
    .card-hold    { border-left: 3px solid #388bfd; }
    .card-reduce  { border-left: 3px solid #d29922; background-color: #1a1500; }

    /* Header */
    .app-header {
        font-size: 1.1rem;
        font-weight: 700;
        color: #e6edf3;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        border-bottom: 1px solid #30363d;
        padding-bottom: 0.5rem;
        margin-bottom: 1.5rem;
    }
    .timestamp {
        color: #8b949e;
        font-size: 0.72rem;
        letter-spacing: 0.05em;
    }

    /* Dividers */
    hr { border-color: #30363d !important; }

    /* Expander */
    details summary { color: #8b949e !important; }

    /* Error / warning */
    .stAlert { border-radius: 4px !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

DEFAULT_CONTEXT = (
    "US and Israel have launched military strikes on Iran on February 28 2026, "
    "killing Supreme Leader Khamenei. Iran has retaliated with strikes across the "
    "Middle East. Oil prices are expected to spike significantly on Monday open. "
    "Markets are pricing in a major risk-off event."
)

SYSTEM_PROMPT = (
    "You are a senior equity analyst at a major investment bank. You provide precise, "
    "data-driven, unemotional investment analysis. You never use emojis. You write in "
    "formal, professional English. You always structure your output clearly with labeled "
    "sections. You base recommendations on technical signals, fundamental context, sector "
    "dynamics, and macroeconomic conditions. You are direct and do not hedge excessively "
    "— you give a clear recommendation."
)


# ── Data layer ───────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)  # 5-minute cache
def fetch_stock_data(ticker: str) -> Tuple[Optional[dict], Optional[str]]:
    """Fetch 90-day OHLCV + fundamentals from yfinance.
    Returns (data_dict, error_string). On success error is None."""
    try:
        import yfinance as yf
    except ImportError:
        return None, "yfinance is not installed. Run: pip install yfinance"

    try:
        tk   = yf.Ticker(ticker.upper())
        info = tk.info  # may raise on bad ticker or network

        # Detect missing / invalid ticker
        current_price = (
            info.get("currentPrice")
            or info.get("regularMarketPrice")
        )
        if current_price is None:
            return None, (
                f"Could not find data for ticker '{ticker.upper()}'. "
                "Please verify the symbol and try again."
            )

        # 90-day history (fetch ~130 calendar days to guarantee 90 trading sessions)
        end   = datetime.today()
        start = end - timedelta(days=130)
        hist  = tk.history(start=start, end=end, auto_adjust=True)
        if hist.empty:
            return None, "No price history available for this ticker."
        hist = hist.tail(90)

        closes   = hist["Close"]
        n        = len(closes)
        avg_vol  = info.get("averageVolume") or 1
        cur_vol  = info.get("regularMarketVolume") or avg_vol

        day_chg   = ((closes.iloc[-1] - closes.iloc[-2]) / closes.iloc[-2] * 100) if n >= 2  else 0.0
        month_chg = ((closes.iloc[-1] - closes.iloc[-22]) / closes.iloc[-22] * 100) if n >= 22 else 0.0
        qtr_chg   = ((closes.iloc[-1] - closes.iloc[0])  / closes.iloc[0]  * 100) if n >= 2  else 0.0

        sma_20 = float(closes.rolling(20).mean().iloc[-1])
        sma_50_series = closes.rolling(50).mean()
        sma_50 = float(sma_50_series.iloc[-1]) if n >= 50 else None

        data = {
            "ticker":          ticker.upper(),
            "company_name":    info.get("longName", ticker.upper()),
            "sector":          info.get("sector", "N/A"),
            "industry":        info.get("industry", "N/A"),
            "current_price":   round(float(current_price), 2),
            "week_52_high":    round(float(info.get("fiftyTwoWeekHigh", 0)), 2),
            "week_52_low":     round(float(info.get("fiftyTwoWeekLow", 0)), 2),
            "market_cap":      info.get("marketCap"),
            "volume_ratio":    round(float(cur_vol) / float(avg_vol), 2),
            "day_change_pct":  round(day_chg,   2),
            "month_change_pct":round(month_chg, 2),
            "three_month_pct": round(qtr_chg,   2),
            "sma_20":          round(sma_20, 2),
            "sma_50":          round(sma_50, 2) if sma_50 is not None else None,
            "above_sma_20":    float(current_price) > sma_20,
            "above_sma_50":    float(current_price) > sma_50 if sma_50 is not None else None,
            "hist":            hist,
        }
        return data, None

    except Exception as exc:
        msg = str(exc)
        if "proxy" in msg.lower() or "tunnel" in msg.lower() or "connect" in msg.lower():
            return None, (
                "Network error: could not reach Yahoo Finance. "
                "Check your internet connection and proxy settings."
            )
        return None, f"Error fetching data: {msg}"


# ── Chart ────────────────────────────────────────────────────────────────────

def build_chart(data: dict, avg_price: Optional[float]) -> go.Figure:
    """Build a professional dark-theme candlestick chart with SMAs."""
    hist  = data["hist"]
    dates = hist.index

    # Candlestick
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=dates,
        open=hist["Open"],
        high=hist["High"],
        low=hist["Low"],
        close=hist["Close"],
        name=data["ticker"],
        increasing=dict(line=dict(color="#3fb950", width=1), fillcolor="#3fb950"),
        decreasing=dict(line=dict(color="#f85149", width=1), fillcolor="#f85149"),
        whiskerwidth=0.6,
    ))

    # SMA 20
    closes = hist["Close"]
    sma20 = closes.rolling(20).mean()
    fig.add_trace(go.Scatter(
        x=dates, y=sma20,
        name="SMA 20",
        line=dict(color="#388bfd", width=1.5, dash="solid"),
        opacity=0.9,
    ))

    # SMA 50 (only if enough data)
    if data["sma_50"] is not None:
        sma50 = closes.rolling(50).mean()
        fig.add_trace(go.Scatter(
            x=dates, y=sma50,
            name="SMA 50",
            line=dict(color="#d29922", width=1.5, dash="solid"),
            opacity=0.9,
        ))

    # Average purchase price line
    if avg_price and avg_price > 0:
        fig.add_hline(
            y=avg_price,
            line=dict(color="#bc8cff", width=1.5, dash="dash"),
            annotation_text=f"Avg cost  ${avg_price:.2f}",
            annotation_position="top left",
            annotation=dict(
                font=dict(color="#bc8cff", size=11),
                bgcolor="#0d1117",
            ),
        )

    title = f"{data['ticker']}  —  {data['company_name']}"
    fig.update_layout(
        title=dict(text=title, font=dict(color="#e6edf3", size=14), x=0),
        paper_bgcolor="#0d1117",
        plot_bgcolor="#0d1117",
        xaxis=dict(
            showgrid=False, zeroline=False,
            color="#8b949e", tickfont=dict(size=10),
            rangeslider=dict(visible=False),
        ),
        yaxis=dict(
            showgrid=False, zeroline=False,
            color="#8b949e", tickfont=dict(size=10),
            side="right",
        ),
        legend=dict(
            orientation="h", y=1.02, x=0,
            font=dict(color="#8b949e", size=10),
            bgcolor="rgba(0,0,0,0)",
        ),
        margin=dict(l=0, r=40, t=50, b=20),
        height=420,
    )
    return fig


# ── Claude prompt builder ────────────────────────────────────────────────────

def build_prompt(
    data: dict,
    avg_price: Optional[float],
    shares: Optional[float],
    geo_context: str,
) -> str:
    """Construct the user message for Claude."""
    cp = data["current_price"]

    pnl_block = ""
    if avg_price and avg_price > 0:
        pnl_pct = (cp - avg_price) / avg_price * 100
        pnl_usd = (cp - avg_price) * (shares or 1)
        shares_str = f"{shares:,.0f} shares  |  " if shares and shares > 0 else ""
        pnl_block = (
            f"\nAverage Purchase Price: ${avg_price:.2f}\n"
            f"Unrealized P&L: {pnl_pct:+.2f}%  "
            f"({shares_str}${pnl_usd:+,.2f} USD)"
        )

    sma20_rel = "above" if data["above_sma_20"] else "below"
    if data["sma_50"] is not None:
        sma50_line = f"50-Day SMA: ${data['sma_50']:.2f} — Price is {('above' if data['above_sma_50'] else 'below')} this level"
    else:
        sma50_line = "50-Day SMA: insufficient history"

    return f"""Analyze the following stock and provide a sell or hold recommendation.

STOCK DATA:
Ticker: {data['ticker']}
Company Name: {data['company_name']}
Sector: {data['sector']}
Industry: {data['industry']}
Current Price: ${cp:.2f}
1-Day Change: {data['day_change_pct']:+.2f}%
1-Month Change: {data['month_change_pct']:+.2f}%
3-Month Change: {data['three_month_pct']:+.2f}%
52-Week High: ${data['week_52_high']:.2f}
52-Week Low: ${data['week_52_low']:.2f}
Current Volume vs Average Volume: {data['volume_ratio']:.2f}x
20-Day SMA: ${data['sma_20']:.2f} — Price is {sma20_rel} this level
{sma50_line}{pnl_block}

CURRENT MARKET CONTEXT:
{geo_context.strip()}

ANALYSIS REQUIRED:
Provide your analysis in the following structure:

1. POSITION SUMMARY
Summarize the current state of this position in 2-3 sentences covering price trend, technical posture, and P&L situation if applicable.

2. SECTOR AND MACRO EXPOSURE
Explain how this specific company's sector and business model is affected by the current geopolitical and macroeconomic context provided above. Be specific about the transmission mechanism — for example, whether the company is exposed through oil prices, consumer spending, supply chains, defense budgets, or credit conditions.

3. TECHNICAL ANALYSIS
Assess the chart posture based on SMA positioning, recent price momentum, and proximity to 52-week highs and lows. State clearly whether the technical picture supports buying, holding, or selling.

4. RISK ASSESSMENT
Identify the top 2 to 3 specific risks to this position in the current environment. Be concrete, not generic.

5. RECOMMENDATION
State clearly: SELL, HOLD, or REDUCE POSITION.
If SELL: provide a recommended limit order price with justification based on expected gap-down at market open given current conditions. State the reasoning for the specific price level chosen.
If HOLD: explain the specific conditions that would change this to a sell recommendation.
If REDUCE: specify what percentage of the position should be sold and at what limit price.

6. CONFIDENCE LEVEL
State your confidence in this recommendation as Low, Medium, or High, and briefly explain why."""


# ── Claude API call ──────────────────────────────────────────────────────────

def call_claude(prompt: str) -> Tuple[Optional[str], Optional[str]]:
    """Send prompt to Claude. Returns (response_text, error)."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        return None, (
            "ANTHROPIC_API_KEY environment variable is not set.\n"
            "Export it before launching the app:\n\n"
            "  export ANTHROPIC_API_KEY=sk-ant-..."
        )
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text, None
    except Exception as exc:
        msg = str(exc)
        if "authentication" in msg.lower() or "api_key" in msg.lower() or "401" in msg:
            return None, "Authentication failed. Check that ANTHROPIC_API_KEY is correct."
        return None, f"Claude API error: {msg}"


# ── Response parser ──────────────────────────────────────────────────────────

SECTION_LABELS = [
    ("1. POSITION SUMMARY",      "Position Summary"),
    ("2. SECTOR AND MACRO",      "Sector and Macro Exposure"),
    ("3. TECHNICAL ANALYSIS",    "Technical Analysis"),
    ("4. RISK ASSESSMENT",       "Risk Assessment"),
    ("5. RECOMMENDATION",        "Recommendation"),
    ("6. CONFIDENCE LEVEL",      "Confidence Level"),
]

def parse_sections(text: str) -> dict:
    """Split Claude response into labelled sections."""
    sections = {}
    lines = text.split("\n")
    current_key = None
    buffer = []

    for line in lines:
        matched = False
        for marker, label in SECTION_LABELS:
            if line.strip().upper().startswith(marker.upper()):
                if current_key:
                    sections[current_key] = "\n".join(buffer).strip()
                current_key = label
                buffer = []
                # keep any text on the same line after the header,
                # but skip pure-uppercase words that are just part of the title
                rest = line.strip()[len(marker):].strip().lstrip(":").strip()
                if rest and not rest.replace(" ", "").isupper():
                    buffer.append(rest)
                matched = True
                break
        if not matched and current_key is not None:
            buffer.append(line)

    if current_key:
        sections[current_key] = "\n".join(buffer).strip()

    return sections


def detect_recommendation(text: str) -> str:
    """Return 'SELL', 'REDUCE', or 'HOLD' from recommendation section text."""
    upper = text.upper()
    if "SELL" in upper:
        return "SELL"
    if "REDUCE" in upper:
        return "REDUCE"
    return "HOLD"


# ── UI helpers ───────────────────────────────────────────────────────────────

def render_analysis_card(title: str, content: str, css_class: str = ""):
    extra = f" {css_class}" if css_class else ""
    st.markdown(
        f"""
        <div class="analysis-card{extra}">
            <h4>{title}</h4>
            <p>{content}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def format_market_cap(mc: Optional[float]) -> str:
    if mc is None:
        return "N/A"
    if mc >= 1e12:
        return f"${mc / 1e12:.2f}T"
    if mc >= 1e9:
        return f"${mc / 1e9:.2f}B"
    if mc >= 1e6:
        return f"${mc / 1e6:.2f}M"
    return f"${mc:,.0f}"


# ── Main application ─────────────────────────────────────────────────────────

def main():
    # ── Header
    st.markdown(
        '<div class="app-header">Equity Position Analyzer</div>',
        unsafe_allow_html=True,
    )

    # ── Sidebar ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("**POSITION INPUTS**")

        ticker_input = st.text_input(
            "Ticker Symbol",
            placeholder="AAPL",
            help="Enter the stock ticker symbol (e.g. AAPL, NKE, LUMN)",
        ).strip().upper()

        avg_price_input = st.number_input(
            "Average Purchase Price ($)",
            min_value=0.0,
            value=0.0,
            step=0.01,
            format="%.2f",
            help="Optional. Used to calculate unrealized P&L.",
        )
        avg_price = avg_price_input if avg_price_input > 0 else None

        shares_input = st.number_input(
            "Shares Held",
            min_value=0.0,
            value=0.0,
            step=1.0,
            format="%.0f",
            help="Optional. Used to calculate total unrealized P&L.",
        )
        shares = shares_input if shares_input > 0 else None

        st.markdown("---")
        st.markdown("**MARKET CONTEXT**")
        geo_context = st.text_area(
            "Current Geopolitical / Market Context",
            value=DEFAULT_CONTEXT,
            height=180,
            help="Describe the current macro/geopolitical environment. Edit to reflect current events.",
        )

        st.markdown("---")
        analyze_btn = st.button("Run Analysis")

    # ── Main panel ───────────────────────────────────────────────────────────
    if not analyze_btn:
        st.markdown(
            """
            <div style="color:#8b949e; font-size:0.85rem; padding:2rem 0; line-height:1.9;">
            Enter a ticker symbol in the sidebar and click <strong style="color:#e6edf3">Run Analysis</strong>
            to generate an AI-powered sell/hold recommendation.<br><br>
            The system will:<br>
            &nbsp;&nbsp;1. Fetch 90 days of live price data via Yahoo Finance<br>
            &nbsp;&nbsp;2. Calculate technical indicators (SMA 20, SMA 50, momentum)<br>
            &nbsp;&nbsp;3. Construct a structured prompt with all market data<br>
            &nbsp;&nbsp;4. Query Claude Sonnet for a formal equity analysis<br>
            &nbsp;&nbsp;5. Display a parsed, section-by-section report
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # ── Validate input ────────────────────────────────────────────────────────
    if not ticker_input:
        st.error("Ticker symbol cannot be empty. Enter a valid symbol in the sidebar.")
        return

    if not geo_context.strip():
        st.error("Market context cannot be empty.")
        return

    # ── Fetch market data ─────────────────────────────────────────────────────
    with st.spinner("Fetching market data and generating analysis..."):

        stock_data, data_err = fetch_stock_data(ticker_input)
        if data_err:
            st.error(data_err)
            return

        # ── Metric tiles ──────────────────────────────────────────────────────
        cp = stock_data["current_price"]

        pnl_pct_str = "N/A"
        pnl_delta   = None
        if avg_price:
            pnl_pct = (cp - avg_price) / avg_price * 100
            pnl_pct_str = f"{pnl_pct:+.2f}%"
            pnl_delta   = f"vs avg ${avg_price:.2f}"

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Current Price",     f"${cp:,.2f}")
        m2.metric("1-Day Change",      f"{stock_data['day_change_pct']:+.2f}%")
        m3.metric("1-Month Change",    f"{stock_data['month_change_pct']:+.2f}%")
        m4.metric("Unrealized P&L",    pnl_pct_str,           delta=pnl_delta)
        m5.metric("Market Cap",        format_market_cap(stock_data.get("market_cap")))

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Chart ─────────────────────────────────────────────────────────────
        fig = build_chart(stock_data, avg_price)
        st.plotly_chart(fig, use_container_width=True)

        # ── Claude API call ───────────────────────────────────────────────────
        prompt       = build_prompt(stock_data, avg_price, shares, geo_context)
        claude_text, api_err = call_claude(prompt)

        if api_err:
            st.error(api_err)
            # Still show chart and data, but no analysis
            return

        # ── Parse + render sections ───────────────────────────────────────────
        st.markdown("---")

        timestamp = datetime.now().strftime("%Y-%m-%d  %H:%M:%S UTC")
        st.markdown(
            f'<div class="timestamp">Analysis generated  {timestamp}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("<br>", unsafe_allow_html=True)

        sections = parse_sections(claude_text)

        # Determine recommendation to color-code the card
        rec_text = sections.get("Recommendation", "")
        rec_type = detect_recommendation(rec_text)
        rec_css  = {"SELL": "card-sell", "REDUCE": "card-reduce"}.get(rec_type, "card-hold")

        ordered_sections = [
            "Position Summary",
            "Sector and Macro Exposure",
            "Technical Analysis",
            "Risk Assessment",
            "Recommendation",
            "Confidence Level",
        ]

        for label in ordered_sections:
            content = sections.get(label)
            if content:
                css = rec_css if label == "Recommendation" else ""
                render_analysis_card(label.upper(), content, css)
            else:
                # Fallback: if parsing missed a section, show raw text once at end
                pass

        # If parsing produced nothing (very unusual formatting), dump raw text
        if not sections:
            render_analysis_card("FULL ANALYSIS", claude_text)


if __name__ == "__main__":
    main()
