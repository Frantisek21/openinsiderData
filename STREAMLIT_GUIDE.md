# 🌐 Streamlit App User Guide

## Quick Start

Launch the app with one command:

```bash
streamlit run streamlit_app.py
```

The app will automatically open in your browser at `http://localhost:8501`

## Understanding Insider Trading Signals

### What is Insider Trading?

Insider trading (legal form) occurs when corporate executives, directors, and employees buy or sell stock in their own companies and file SEC Form 4 to report these transactions. This information is public and can provide valuable insights into how insiders view their company's prospects.

### Signal Strength

**Strongest Signals:**
- 🟢 **Cluster Buys**: Multiple insiders buying within a week suggests strong conviction
- 👔 **CEO/CFO Purchases**: C-suite buying with their own money is bullish

**Moderate Signals:**
- ⬆️ **Large Purchases**: Significant dollar amounts indicate confidence
- 💰 **Purchases $100k+**: Substantial investments

**Weaker Signals:**
- ⬇️ **Sales**: Can occur for many reasons (diversification, taxes, etc.)
- 🔴 **Cluster Sells**: May indicate concerns, but less reliable than cluster buys

## App Features

### 1. Watchlist Feature ⭐ NEW!

Track your favorite stocks and quickly filter insider activity:

**How to use:**
1. In the sidebar, find the "⭐ Watchlist" section
2. Type a ticker symbol (e.g., AAPL) and click ➕
3. Your watchlist is saved automatically (persists between sessions)
4. Check "📌 Show only watchlist" to filter data to your tracked tickers
5. Click ❌ next to any ticker to remove it
6. Use "🗑️ Clear All" to reset your watchlist

**Benefits:**
- Focus on specific stocks you're interested in
- Quickly see if any insiders are trading your holdings
- Watchlist persists across sessions (saved to `.watchlist.json`)
- Filter visualizations and exports to watchlist only

### 2. Quick Links 🔗 NEW!

Every ticker in the data table now has direct links to:

**📄 SEC** - View all Form 4 filings for this company on SEC.gov
**🔍 OpenInsider** - See company page on OpenInsider with detailed history
**💹 Yahoo Finance** - Check current stock price and charts

**How to access:**
- Links appear below the data table in an expandable "Quick Links" section
- Click any icon to open in a new tab
- Links are available for all unique tickers in the current view

### 3. Export Tickers Only 📋 NEW!

Need just the ticker symbols for your trading platform?

**What it does:**
- Exports only unique ticker symbols as comma-separated text
- Perfect for importing to trading platforms, screeners, or watchlists
- Shows preview before download
- Respects current filters (search, watchlist, etc.)

**How to use:**
1. Go to the "💾 Export" tab
2. Click "📋 Export Tickers Only"
3. Get a .txt file with format: AAPL, MSFT, GOOGL, TSLA

**Use cases:**
- Import to your broker's watchlist
- Paste into stock screeners
- Quick copy for research
- Share ticker lists with others

### 4. Preset Screeners

The sidebar offers 7 preset screeners optimized for different strategies:

#### 🟢 Latest Cluster Buys
**Best for:** Finding strong bullish signals
**What it shows:** Stocks where 2+ insiders bought within a week
**Why it matters:** Multiple insiders rarely buy simultaneously unless they see opportunity

#### 🔴 Latest Cluster Sells
**Best for:** Risk management
**What it shows:** Stocks where 2+ insiders sold within a week
**Why it matters:** May indicate concerns, though less predictive than buys

#### ⬆️ Latest Insider Purchases
**Best for:** Broad market scanning
**What it shows:** All recent insider purchases
**Why it matters:** General overview of insider sentiment

#### ⬇️ Latest Insider Sales
**Best for:** Comprehensive analysis
**What it shows:** All recent insider sales
**Why it matters:** Context for overall insider activity

#### 👔 CEO/CFO Purchases $25k+
**Best for:** High-conviction signals
**What it shows:** C-suite purchases of $25,000+
**Why it matters:** CEOs and CFOs have the best company insight

#### 💰 Large Purchases $100k+
**Best for:** Significant commitment tracking
**What it shows:** Any insider purchases over $100,000
**Why it matters:** Large dollar amounts indicate strong conviction

#### 🪙 Latest Penny Stock Buys
**Best for:** Speculative opportunities (high risk)
**What it shows:** Insider buys in stocks under $5
**Why it matters:** High volatility potential

#### 🔧 Custom Screener
**Best for:** Advanced users with specific criteria
**What it shows:** User-defined filters
**Why it matters:** Tailor searches to your strategy

### 2. Time Range Control

**Days to look back:** 1-365 days
- **1-7 days**: Latest activity, most timely
- **30 days**: Monthly trends
- **90 days**: Quarterly patterns
- **365 days**: Annual overview

### 3. Custom Filters (Custom Screener Mode)

**Transaction Type:**
- Purchases Only (bullish signals)
- Sales Only (for completeness)
- Both (full picture)

**Value Range:**
- Min Value: Filter for significant investments
- Max Value: Exclude outlier mega-purchases

**Price Range:**
- Min Price: Avoid penny stocks
- Max Price: Focus on specific price ranges

**Cluster Activity:**
- Enable to show only cluster activity
- Stronger signals than individual trades

### 4. Data Views

#### 📋 Data Table
- **Search**: Filter by ticker or company name
- **Rows**: Control display size (25, 50, 100, 500)
- **Sortable**: Click column headers to sort
- **Full data**: All transaction details visible

**Key Columns:**
- **Filing Date**: When Form 4 was filed with SEC
- **Trade Date**: When transaction occurred
- **Ticker**: Stock symbol
- **Company Name**: Full company name
- **Insider Name**: Person who traded
- **Title**: Insider's position (CEO, Director, etc.)
- **Trans Type**: P (Purchase), S (Sale), etc.
- **Price**: Share price at transaction
- **Qty**: Number of shares traded
- **Value**: Total transaction value
- **Shares Held**: Insider's total position after trade

#### 📈 Visualizations

**Top 10 Companies by Transaction Value:**
- Bar chart showing which companies have most insider activity
- Sorted by total dollar value
- Useful for identifying hot stocks

**Transaction Type Distribution:**
- Pie chart showing breakdown of transaction types
- Quick view of buy/sell ratio
- P (Purchase), S (Sale), A (Award), etc.

**Transaction Timeline:**
- Line chart showing activity over time
- Identify trends and spikes
- Total value plotted by date

#### 💾 Export

**CSV Format:**
- Best for: Excel, Google Sheets, data analysis
- Size: Smaller file size
- Compatibility: Universal

**Excel Format:**
- Best for: Direct Excel usage
- Size: Slightly larger
- Features: Formatted sheets

**Tip:** Use search/filter before exporting to create focused datasets

### 5. Summary Statistics

Top of page shows at-a-glance metrics:
- **Total Transactions**: Number of trades found
- **Unique Tickers**: How many different stocks
- **Total Value**: Combined dollar value of all trades
- **Buys/Sells**: Ratio of purchases to sales

## Interpreting Results

### Strong Bullish Signals
✅ Cluster buys (2+ insiders)
✅ CEO/CFO purchases
✅ Large dollar amounts ($100k+)
✅ Recent filing dates (within days)
✅ Low stock price (more upside potential)

### Caution Signals
⚠️ Cluster sells
⚠️ Very small purchases (token amounts)
⚠️ Sales significantly outweigh purchases
⚠️ Delayed filings (trade vs filing date gap)

### Context Matters
- **Industry trends**: Compare to sector activity
- **Company news**: Check for recent announcements
- **Market conditions**: Bear markets see more insider buying
- **Historical patterns**: Research the company's insider history

## Tips & Best Practices

### 1. Start with Cluster Buys
The strongest signal for beginners. Multiple insiders rarely buy together without reason.

### 2. Focus on Recent Activity
Set "Days to look back" to 7 or 30 for most timely information.

### 3. Cross-Reference
Use multiple screeners to build conviction:
1. Check cluster buys
2. Verify with CEO/CFO purchases
3. Review overall purchase volume

### 4. Look at the Trend
A single purchase is interesting; sustained buying is compelling.

### 5. Consider Position Size
- $10k purchase by someone worth $100M: Less significant
- $100k purchase by someone worth $500k: Very significant

### 6. Export for Deeper Analysis
Download data to Excel/CSV for:
- Tracking over time
- Combining with price data
- Building watchlists
- Creating alerts

### 7. Use Visualizations
Charts quickly reveal:
- Which stocks have most activity
- Whether buys or sells dominate
- Activity spikes or trends

## Common Use Cases

### Case 1: Monitor Your Portfolio ⭐ NEW!
**Goal:** Track insider activity in stocks you own
**Steps:**
1. Add your holdings to watchlist (e.g., AAPL, MSFT, TSLA)
2. Select "Latest Insider Purchases"
3. Check "📌 Show only watchlist"
4. See if any insiders are buying your stocks
5. Export tickers of stocks with recent buys

**Why it matters:** If insiders are buying your holdings, that's a positive signal

### Case 2: Daily Market Scan
**Goal:** Find new opportunities
**Steps:**
1. Select "Latest Cluster Buys"
2. Set to 7 days
3. Review top 10 companies chart
4. Export promising tickers

### Case 2: Validate Investment Idea
**Goal:** Confirm your research
**Steps:**
1. Select "Custom Screener"
2. Search for your ticker
3. Check for recent insider buys
4. Review insider titles (CEO = more important)

### Case 3: Risk Assessment
**Goal:** Check for insider selling
**Steps:**
1. Select "Latest Cluster Sells"
2. Search for your holdings
3. Review if your stocks appear
4. Investigate any cluster selling

### Case 4: CEO Confidence Tracker
**Goal:** Find C-suite conviction
**Steps:**
1. Select "CEO/CFO Purchases $25k+"
2. Set to 30 days
3. Sort by value (largest first)
4. Research top companies

### Case 5: Trend Analysis
**Goal:** Understand sector patterns
**Steps:**
1. Select "Latest Insider Purchases"
2. Set to 90-365 days
3. Export full dataset
4. Filter by sector in Excel
5. Chart activity over time

## Troubleshooting

### No Data Appearing
- **Check internet connection**: App fetches live data
- **Try different time range**: Expand "Days to look back"
- **Verify screener**: Some days have no cluster activity
- **Weekend/after hours**: OpenInsider updates 6am-10pm ET

### App Won't Start
- **Check dependencies**: Run `pip install -r requirements.txt`
- **Port conflict**: Change port with `streamlit run streamlit_app.py --server.port 8502`
- **Python version**: Requires Python 3.8+

### Slow Performance
- **Reduce time range**: Try 7 days instead of 365
- **Clear cache**: Restart app (Ctrl+C, then rerun)
- **Check network**: Slow connection affects fetching

### Data Looks Wrong
- **Cache issue**: Click "Fetch Data" again
- **OpenInsider changes**: Website structure may change
- **File bug report**: Check GitHub issues

## Understanding Transaction Types

| Code | Meaning | Bullish/Bearish |
|------|---------|-----------------|
| P | Purchase | 🟢 Bullish |
| S | Sale | 🔴 Bearish |
| A | Award | ⚪ Neutral (compensation) |
| M | Options Exercise | ⚪ Neutral (often followed by sale) |
| F | Tax | ⚪ Neutral (tax obligations) |
| G | Gift | ⚪ Neutral |
| D | Disposition | 🔴 Slightly Bearish |
| X | Exercise | ⚪ Neutral |
| C | Conversion | ⚪ Neutral |

**Focus on:** P (Purchase) for bullish signals

## Data Updates

- **Source**: SEC EDGAR (official government database)
- **Refresh**: Data updated throughout trading days
- **Timing**: 6:00 AM - 10:00 PM ET on business days
- **Lag**: Insiders have 2 business days to file Form 4
- **Weekends**: No new filings, but you can view historical

## Privacy & Legal

- **All data is public**: Sourced from SEC filings
- **Educational use**: This tool is for learning/research
- **Not financial advice**: Always do your own due diligence
- **Respect OpenInsider**: Uses data responsibly with caching

## Keyboard Shortcuts

When Streamlit app is active:
- **`R`**: Rerun the app
- **`C`**: Clear cache
- **`?`**: Show keyboard shortcuts

## Advanced: URL Parameters

You can bookmark specific configurations:
```
http://localhost:8501/?screener=cluster_buys&days=7
```

## Need Help?

1. Check this guide first
2. Review main README.md
3. Check CLAUDE.md for technical details
4. Open GitHub issue for bugs
5. Review OpenInsider.com directly for data questions

## What's Next?

Once comfortable with the app:
1. **Automate**: Use CLI script for scheduled scraping
2. **Integrate**: Combine with your trading platform
3. **Analyze**: Build statistical models on exported data
4. **Track**: Monitor specific insiders over time
5. **Alert**: Set up notifications for cluster activity

---

**Happy Trading! 📈**

Remember: Insider buying is one of many factors. Always combine with fundamental analysis, technical analysis, and proper risk management.
