# 📈 OpenInsider Data Scraper

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Code Style](https://img.shields.io/badge/code%20style-black-black.svg)](https://github.com/psf/black)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B.svg)](https://streamlit.io)

A Python toolkit for insider trading research and AI-powered equity position analysis, with both CLI and web-based Streamlit interfaces.

## ✨ Features

- Multi-threaded data collection for high performance
- Intelligent caching system to minimize server load
- Configurable filters for transaction types and values
- Flexible data export in CSV and Parquet formats
- Comprehensive logging and error handling
- Automatic retry mechanism for failed requests
- Progress tracking with progress bar
- Docker support for easy deployment
- AI-powered sell/hold analysis via Claude API

## 🎯 Three Ways to Use

### 1. 🤖 AI Equity Analyzer (New)
AI-powered sell/hold recommendation for any stock position using Claude Sonnet + yfinance.

```bash
export ANTHROPIC_API_KEY=sk-ant-...
streamlit run analysis_app.py
```

**Features:**
- 90-day candlestick chart with SMA 20, SMA 50, and avg-cost overlay
- Unrealized P&L calculation from your average purchase price
- 6-section structured analysis: Position Summary, Sector/Macro, Technical, Risk, Recommendation, Confidence
- Color-coded recommendation card (SELL / HOLD / REDUCE)
- Editable geopolitical/market context for scenario analysis
- Dark professional terminal theme, no emojis

**Requires:** `ANTHROPIC_API_KEY` environment variable

### 2. 🌐 Insider Screener App
A user-friendly web interface with preset screeners and interactive visualizations.

```bash
streamlit run streamlit_app.py
```

**Features:**
- 🟢 **Cluster Buys**: Multiple insiders buying - strong bullish signal
- 🔴 **Cluster Sells**: Multiple insiders selling
- ⬆️ **Latest Purchases**: All recent insider buys
- ⬇️ **Latest Sales**: All recent insider sells
- 👔 **CEO/CFO Purchases**: C-suite purchases $25k+
- 💰 **Large Purchases**: Insider buys $100k+
- 🪙 **Penny Stock Buys**: Purchases in stocks under $5
- 🔧 **Custom Screener**: Build your own filters
- 📊 **Interactive Charts**: Visualize insider activity
- 💾 **Export**: Download as CSV, Excel, or Tickers Only
- ⭐ **Watchlist**: Track specific tickers with persistence
- 🔗 **Quick Links**: Direct links to SEC filings, OpenInsider, and Yahoo Finance

### 3. ⚙️ CLI Script (Advanced Users)
Automated batch scraping with configuration file.

```bash
python openinsider_scraper.py
```

## 🚀 Installation

1. Clone the repository:
```bash
git clone git@github.com:sd3v/openinsiderData.git
cd openinsiderData
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## ⚙️ Configuration

All settings are managed through `config.yaml`:

### 📁 Output Settings
```yaml
output:
  directory: data       # Output directory for scraped data
  filename: insider     # Base filename for output files
  format: csv          # Output format (csv or parquet)
```

### 🔄 Scraping Settings
```yaml
scraping:
  start_year: 2024           # Start year
  start_month: 3             # Start month
  max_workers: 10            # Number of parallel downloads
  retry_attempts: 3          # Number of retry attempts
  timeout: 30               # Request timeout in seconds
```

### 🔎 Filter Settings
```yaml
filters:
  min_transaction_value: 50000  # Minimum transaction value in USD
  transaction_types:            # Transaction types to include
    - P - Purchase
    - S - Sale
    - F - Tax
  exclude_companies: []         # Companies to exclude (by ticker)
  min_shares_traded: 100        # Minimum number of shares
```

### 📝 Logging Settings
```yaml
logging:
  level: INFO          # Logging level (DEBUG, INFO, WARNING, ERROR)
  file: scraper.log    # Log file name
  rotate_logs: true    # Enable log rotation
  max_log_size: 10     # Max log size in MB
```

### 💾 Cache Settings
```yaml
cache:
  enabled: true        # Enable caching
  directory: .cache    # Cache directory
  max_age: 24         # Cache max age in hours
```

## 🔧 Usage

### AI Equity Analyzer

1. Set your Anthropic API key:
```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

2. Launch the app:
```bash
streamlit run analysis_app.py
```

3. Enter a ticker, your average purchase price, shares held, and the current market context

4. Click "Run Analysis" — the app fetches live price data and returns a structured 6-section report

### Insider Screener App

1. Launch the app:
```bash
streamlit run streamlit_app.py
```

2. Open your browser (usually auto-opens to http://localhost:8501)

3. Select a preset screener from the sidebar:
   - Latest Cluster Buys (recommended for strong signals)
   - Latest Cluster Sells
   - CEO/CFO Purchases $25k+
   - Or create a custom screener

4. Adjust time range and filters

5. Click "Fetch Data" to load insider trades

6. Explore data in tabs:
   - **Data Table**: Searchable, filterable table with quick links to SEC/OpenInsider/Yahoo
   - **Visualizations**: Interactive charts
   - **Export**: Download CSV, Excel, or Tickers Only

### CLI Script

Run the traditional scraper:
```bash
python openinsider_scraper.py
```

Configure via `config.yaml` (see Configuration section below).

## 🐳 Docker Support

Build the container:
```bash
docker build -t openinsider-scraper .
```

Run the container:
```bash
docker run -v $(pwd)/data:/app/data openinsider-scraper
```

## 💼 Transaction Types

Available transaction types:
- P - Purchase
- S - Sale
- F - Tax
- D - Disposition
- G - Gift
- X - Exercise
- M - Options Exercise
- C - Conversion
- W - Will/Inheritance
- H - Holdings
- O - Other

## 👥 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 🔍 Troubleshooting

- If you encounter rate limiting, adjust the `max_workers` setting
- For memory issues, try using Parquet format for large datasets
- Check the log file for detailed error messages

## ⚠️ Disclaimer

This tool is for educational purposes only. Ensure you comply with the website's terms of service and local regulations when scraping data.
