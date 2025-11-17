import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Optional
import time
import json
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="OpenInsider Trading Tracker",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    </style>
    """, unsafe_allow_html=True)


class OpenInsiderStreamlit:
    """Streamlit-based OpenInsider scraper with preset screeners"""

    PRESET_SCREENERS = {
        "Latest Cluster Buys": {
            "description": "Multiple insiders buying within a week - strong bullish signal",
            "params": {"pcls": "1"},  # Cluster buys parameter
            "icon": "🟢"
        },
        "Latest Cluster Sells": {
            "description": "Multiple insiders selling within a week",
            "params": {"scls": "1"},  # Cluster sells parameter
            "icon": "🔴"
        },
        "Latest Insider Purchases": {
            "description": "All recent insider purchases",
            "params": {"xs": "1"},  # Exclude sales
            "icon": "⬆️"
        },
        "Latest Insider Sales": {
            "description": "All recent insider sales",
            "params": {"xp": "1"},  # Exclude purchases
            "icon": "⬇️"
        },
        "CEO/CFO Purchases $25k+": {
            "description": "CEO or CFO purchases of $25,000 or more",
            "params": {"xs": "1", "vl": "25000", "xceo": "0", "xcfo": "0"},
            "icon": "👔"
        },
        "Large Purchases $100k+": {
            "description": "Insider purchases over $100,000",
            "params": {"xs": "1", "vl": "100000"},
            "icon": "💰"
        },
        "Latest Penny Stock Buys": {
            "description": "Insider purchases in stocks under $5",
            "params": {"xs": "1", "pl": "0", "ph": "5"},
            "icon": "🪙"
        }
    }

    @staticmethod
    @st.cache_data(ttl=3600)  # Cache for 1 hour
    def fetch_data(screener_type: str, days: int = 7, custom_params: Optional[Dict] = None) -> pd.DataFrame:
        """Fetch data from OpenInsider with caching"""

        # Build URL
        base_url = "http://openinsider.com/screener"

        # Get preset parameters or use custom
        if screener_type != "Custom" and screener_type in OpenInsiderStreamlit.PRESET_SCREENERS:
            params = OpenInsiderStreamlit.PRESET_SCREENERS[screener_type]["params"].copy()
        else:
            params = custom_params.copy() if custom_params else {}

        # Add common parameters
        params.update({
            "s": "",
            "o": "",
            "fd": days if days > 0 else -1,
            "fdr": "",
            "td": "0",
            "tdr": "",
            "fdlyl": "",
            "fdlyh": "",
            "daysago": "",
            "sic1": "-1",
            "sicl": "100",
            "sich": "9999",
            "grp": "0",
            "nfl": "",
            "nfh": "",
            "nil": "",
            "nih": "",
            "nol": "",
            "noh": "",
            "v2l": "",
            "v2h": "",
            "oc2l": "",
            "oc2h": "",
            "sortcol": "0",
            "cnt": "1000",
            "page": "1"
        })

        try:
            response = requests.get(base_url, params=params, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')
            table = soup.find('table', {'class': 'tinytable'})

            if not table:
                st.warning("No data found for the selected criteria")
                return pd.DataFrame()

            # Parse table
            headers = []
            header_row = table.find('thead')
            if header_row:
                headers = [th.text.strip() for th in header_row.find_all('th')]

            rows = []
            tbody = table.find('tbody')
            if tbody:
                for row in tbody.find_all('tr'):
                    cols = row.find_all('td')
                    if cols:
                        row_data = []
                        for col in cols:
                            # Get link text if available, otherwise cell text
                            link = col.find('a')
                            row_data.append(link.text.strip() if link else col.text.strip())
                        rows.append(row_data)

            # Create DataFrame
            if headers and rows:
                df = pd.DataFrame(rows, columns=headers)
                return df
            else:
                st.warning("Could not parse table structure")
                return pd.DataFrame()

        except requests.exceptions.RequestException as e:
            st.error(f"Error fetching data: {str(e)}")
            return pd.DataFrame()
        except Exception as e:
            st.error(f"Error parsing data: {str(e)}")
            return pd.DataFrame()

    @staticmethod
    def clean_currency(value: str) -> float:
        """Clean currency values"""
        if not value or value.lower() in ['n/a', 'new', '']:
            return 0.0
        try:
            cleaned = value.replace('$', '').replace(',', '').replace('+', '')
            if '%' in cleaned:
                return 0.0
            return float(cleaned)
        except:
            return 0.0

    @staticmethod
    def clean_number(value: str) -> float:
        """Clean numeric values"""
        if not value or value.lower() in ['n/a', 'new', '']:
            return 0.0
        try:
            cleaned = value.replace(',', '').replace('+', '')
            return float(cleaned)
        except:
            return 0.0

    @staticmethod
    def create_link_html(ticker: str, text: str = None) -> str:
        """Create HTML for clickable links to SEC, OpenInsider, and Yahoo Finance"""
        if not ticker or ticker.lower() in ['n/a', '']:
            return ticker

        display_text = text or ticker

        # URLs
        sec_url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={ticker}&type=4&dateb=&owner=only&count=100"
        openinsider_url = f"http://openinsider.com/{ticker}"
        yahoo_url = f"https://finance.yahoo.com/quote/{ticker}"

        # Create compact link HTML
        html = f'''
        <div style="display: flex; align-items: center; gap: 8px;">
            <strong>{display_text}</strong>
            <a href="{sec_url}" target="_blank" style="font-size: 0.8em;" title="SEC Filings">📄</a>
            <a href="{openinsider_url}" target="_blank" style="font-size: 0.8em;" title="OpenInsider">🔍</a>
            <a href="{yahoo_url}" target="_blank" style="font-size: 0.8em;" title="Yahoo Finance">💹</a>
        </div>
        '''
        return html

    @staticmethod
    def load_watchlist() -> List[str]:
        """Load watchlist from file"""
        watchlist_file = Path(".watchlist.json")
        if watchlist_file.exists():
            try:
                with open(watchlist_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    @staticmethod
    def save_watchlist(watchlist: List[str]) -> None:
        """Save watchlist to file"""
        watchlist_file = Path(".watchlist.json")
        try:
            with open(watchlist_file, 'w') as f:
                json.dump(watchlist, f)
        except Exception as e:
            st.error(f"Error saving watchlist: {e}")


def main():
    """Main Streamlit application"""

    # Header
    st.markdown('<p class="main-header">📈 OpenInsider Trading Tracker</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Real-time SEC Form 4 Insider Trading Analysis</p>', unsafe_allow_html=True)

    # Sidebar
    st.sidebar.title("⚙️ Configuration")

    # Screener selection
    st.sidebar.subheader("Select Screener")

    screener_options = list(OpenInsiderStreamlit.PRESET_SCREENERS.keys()) + ["Custom"]
    screener_icons = [OpenInsiderStreamlit.PRESET_SCREENERS[s]["icon"] for s in OpenInsiderStreamlit.PRESET_SCREENERS.keys()] + ["🔧"]

    screener_display = [f"{icon} {name}" for icon, name in zip(screener_icons, screener_options)]
    selected_display = st.sidebar.selectbox(
        "Choose a preset screener:",
        screener_display,
        index=0
    )

    # Extract actual screener name
    selected_screener = screener_options[screener_display.index(selected_display)]

    # Show description
    if selected_screener != "Custom":
        st.sidebar.info(OpenInsiderStreamlit.PRESET_SCREENERS[selected_screener]["description"])

    # Time range
    st.sidebar.subheader("Time Range")
    days_back = st.sidebar.slider(
        "Days to look back:",
        min_value=1,
        max_value=365,
        value=7,
        help="Number of days to look back from today"
    )

    # Watchlist section
    st.sidebar.markdown("---")
    st.sidebar.subheader("⭐ Watchlist")

    # Initialize watchlist in session state
    if 'watchlist' not in st.session_state:
        st.session_state['watchlist'] = OpenInsiderStreamlit.load_watchlist()

    # Add ticker to watchlist
    col1, col2 = st.sidebar.columns([3, 1])
    with col1:
        new_ticker = st.text_input("Add ticker:", "", key="new_ticker_input", label_visibility="collapsed", placeholder="e.g., AAPL")
    with col2:
        if st.button("➕", help="Add to watchlist"):
            if new_ticker and new_ticker.upper() not in st.session_state['watchlist']:
                st.session_state['watchlist'].append(new_ticker.upper())
                OpenInsiderStreamlit.save_watchlist(st.session_state['watchlist'])
                st.success(f"Added {new_ticker.upper()}")
                st.rerun()

    # Display watchlist
    if st.session_state['watchlist']:
        st.sidebar.write(f"**Tracking {len(st.session_state['watchlist'])} ticker(s):**")

        # Display with remove buttons
        for ticker in st.session_state['watchlist'][:]:  # Copy list to avoid modification during iteration
            col1, col2 = st.sidebar.columns([4, 1])
            with col1:
                st.write(f"• {ticker}")
            with col2:
                if st.button("❌", key=f"remove_{ticker}", help=f"Remove {ticker}"):
                    st.session_state['watchlist'].remove(ticker)
                    OpenInsiderStreamlit.save_watchlist(st.session_state['watchlist'])
                    st.rerun()

        # Filter by watchlist checkbox
        filter_watchlist = st.sidebar.checkbox("📌 Show only watchlist", key="filter_watchlist")

        # Clear all button
        if st.sidebar.button("🗑️ Clear All"):
            st.session_state['watchlist'] = []
            OpenInsiderStreamlit.save_watchlist([])
            st.rerun()
    else:
        st.sidebar.info("Add tickers to track specific stocks")
        filter_watchlist = False

    st.sidebar.markdown("---")

    # Custom filters (shown for Custom screener)
    custom_params = {}
    if selected_screener == "Custom":
        st.sidebar.subheader("Custom Filters")

        transaction_type = st.sidebar.multiselect(
            "Transaction Type:",
            ["Purchases Only", "Sales Only", "Both"],
            default=["Both"]
        )

        if "Purchases Only" in transaction_type:
            custom_params["xs"] = "1"  # Exclude sales
        elif "Sales Only" in transaction_type:
            custom_params["xp"] = "1"  # Exclude purchases

        col1, col2 = st.sidebar.columns(2)
        with col1:
            min_value = st.number_input("Min Value ($):", min_value=0, value=0, step=1000)
        with col2:
            max_value = st.number_input("Max Value ($):", min_value=0, value=0, step=1000)

        if min_value > 0:
            custom_params["vl"] = str(min_value)
        if max_value > 0:
            custom_params["vh"] = str(max_value)

        col1, col2 = st.sidebar.columns(2)
        with col1:
            min_price = st.number_input("Min Price ($):", min_value=0.0, value=0.0, step=1.0)
        with col2:
            max_price = st.number_input("Max Price ($):", min_value=0.0, value=0.0, step=1.0)

        if min_price > 0:
            custom_params["pl"] = str(min_price)
        if max_price > 0:
            custom_params["ph"] = str(max_price)

        cluster = st.sidebar.checkbox("Cluster Activity Only")
        if cluster:
            custom_params["pcls"] = "1"

    # Fetch button
    if st.sidebar.button("🔄 Fetch Data", type="primary"):
        st.session_state['trigger_fetch'] = True

    # Auto-fetch on first load
    if 'trigger_fetch' not in st.session_state:
        st.session_state['trigger_fetch'] = True

    # Main content area
    if st.session_state.get('trigger_fetch', False):
        with st.spinner("Fetching insider trading data..."):
            df = OpenInsiderStreamlit.fetch_data(
                selected_screener,
                days_back,
                custom_params if selected_screener == "Custom" else None
            )

        if not df.empty:
            # Summary metrics
            st.subheader("📊 Summary Statistics")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Transactions", len(df))

            with col2:
                # Count unique tickers
                ticker_col = next((col for col in df.columns if 'ticker' in col.lower()), None)
                if ticker_col:
                    st.metric("Unique Tickers", df[ticker_col].nunique())
                else:
                    st.metric("Unique Tickers", "N/A")

            with col3:
                # Calculate total value if Value column exists
                value_col = next((col for col in df.columns if 'value' in col.lower()), None)
                if value_col:
                    total_value = df[value_col].apply(OpenInsiderStreamlit.clean_currency).sum()
                    st.metric("Total Value", f"${total_value:,.0f}")
                else:
                    st.metric("Total Value", "N/A")

            with col4:
                # Transaction type distribution
                trans_col = next((col for col in df.columns if 'trans' in col.lower()), None)
                if trans_col:
                    purchase_count = df[trans_col].str.contains('P', case=False, na=False).sum()
                    sale_count = df[trans_col].str.contains('S', case=False, na=False).sum()
                    st.metric("Buys/Sells", f"{purchase_count}/{sale_count}")
                else:
                    st.metric("Buys/Sells", "N/A")

            # Tabs for different views
            tab1, tab2, tab3 = st.tabs(["📋 Data Table", "📈 Visualizations", "💾 Export"])

            with tab1:
                st.subheader("Insider Trading Data")

                # Add filters
                col1, col2 = st.columns(2)
                with col1:
                    search_term = st.text_input("🔍 Search (ticker or company):", "")
                with col2:
                    rows_to_show = st.selectbox("Rows to display:", [25, 50, 100, 500], index=1)

                # Filter dataframe
                display_df = df.copy()

                # Apply watchlist filter if enabled
                if filter_watchlist and st.session_state.get('watchlist'):
                    if ticker_col:
                        display_df = display_df[display_df[ticker_col].str.upper().isin([t.upper() for t in st.session_state['watchlist']])]

                # Apply search filter
                if search_term:
                    mask = display_df.astype(str).apply(
                        lambda x: x.str.contains(search_term, case=False, na=False)
                    ).any(axis=1)
                    display_df = display_df[mask]

                # Show watchlist badge if filtered
                if filter_watchlist and st.session_state.get('watchlist'):
                    st.info(f"📌 Filtered to watchlist: {', '.join(st.session_state['watchlist'])}")

                # Create display dataframe with links
                display_df_html = display_df.copy()

                # Add clickable links to ticker column
                if ticker_col and ticker_col in display_df_html.columns:
                    # Store original ticker column
                    display_df_html['_ticker_original'] = display_df_html[ticker_col]

                    # Create HTML links
                    display_df_html[ticker_col] = display_df_html[ticker_col].apply(
                        lambda x: OpenInsiderStreamlit.create_link_html(x)
                    )

                # Display table with HTML (note: st.dataframe doesn't render HTML, so we'll use markdown for key info)
                st.write("**Quick Links:** Click ticker symbols below to view on SEC 📄, OpenInsider 🔍, or Yahoo Finance 💹")

                # Display standard dataframe (we'll add a separate section for links)
                st.dataframe(
                    display_df.head(rows_to_show),
                    use_container_width=True,
                    height=400
                )

                st.caption(f"Showing {min(len(display_df), rows_to_show)} of {len(display_df)} transactions")

                # Add quick links section below table
                if ticker_col and not display_df.empty:
                    with st.expander("🔗 Quick Links for Tickers in View"):
                        unique_tickers = display_df.head(rows_to_show)[ticker_col].unique()[:20]  # Show first 20
                        cols = st.columns(4)
                        for idx, ticker in enumerate(unique_tickers):
                            if ticker and str(ticker).lower() != 'n/a':
                                with cols[idx % 4]:
                                    st.markdown(f"**{ticker}**")
                                    sec_url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={ticker}&type=4&dateb=&owner=only&count=100"
                                    oi_url = f"http://openinsider.com/{ticker}"
                                    yf_url = f"https://finance.yahoo.com/quote/{ticker}"
                                    st.markdown(f"[📄 SEC]({sec_url}) | [🔍 OI]({oi_url}) | [💹 Yahoo]({yf_url})", unsafe_allow_html=True)

            with tab2:
                st.subheader("Data Visualizations")

                # Create visualizations
                viz_col1, viz_col2 = st.columns(2)

                with viz_col1:
                    # Top companies by transaction value
                    if value_col and ticker_col:
                        st.write("**Top 10 Companies by Transaction Value**")
                        df_viz = df.copy()
                        df_viz['clean_value'] = df_viz[value_col].apply(OpenInsiderStreamlit.clean_currency)
                        top_companies = df_viz.groupby(ticker_col)['clean_value'].sum().nlargest(10).reset_index()

                        fig = px.bar(
                            top_companies,
                            x=ticker_col,
                            y='clean_value',
                            title="",
                            labels={'clean_value': 'Total Value ($)', ticker_col: 'Ticker'}
                        )
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

                with viz_col2:
                    # Transaction type distribution
                    if trans_col:
                        st.write("**Transaction Type Distribution**")
                        trans_dist = df[trans_col].value_counts().head(10)

                        fig = px.pie(
                            values=trans_dist.values,
                            names=trans_dist.index,
                            title=""
                        )
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

                # Timeline of transactions
                date_col = next((col for col in df.columns if 'filing' in col.lower() or 'date' in col.lower()), None)
                if date_col and value_col:
                    st.write("**Transaction Timeline**")
                    df_timeline = df.copy()
                    df_timeline['clean_value'] = df_timeline[value_col].apply(OpenInsiderStreamlit.clean_currency)

                    # Aggregate by date
                    timeline = df_timeline.groupby(date_col)['clean_value'].sum().reset_index()

                    fig = px.line(
                        timeline,
                        x=date_col,
                        y='clean_value',
                        title="",
                        labels={'clean_value': 'Total Value ($)', date_col: 'Date'}
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

            with tab3:
                st.subheader("Export Data")

                # Use the filtered dataframe for export
                export_df = display_df if 'display_df' in locals() else df

                col1, col2, col3 = st.columns(3)

                with col1:
                    # CSV export
                    csv = export_df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download as CSV",
                        data=csv,
                        file_name=f"insider_trades_{selected_screener.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

                with col2:
                    # Excel export (requires openpyxl)
                    try:
                        from io import BytesIO
                        buffer = BytesIO()
                        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                            export_df.to_excel(writer, index=False, sheet_name='Insider Trades')

                        st.download_button(
                            label="📥 Download as Excel",
                            data=buffer.getvalue(),
                            file_name=f"insider_trades_{selected_screener.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    except ImportError:
                        st.info("Install openpyxl for Excel export: pip install openpyxl")

                with col3:
                    # Tickers only export
                    if ticker_col and ticker_col in export_df.columns:
                        unique_tickers = export_df[ticker_col].dropna().unique()
                        tickers_text = ', '.join(sorted([str(t) for t in unique_tickers if str(t).lower() != 'n/a']))

                        st.download_button(
                            label="📋 Export Tickers Only",
                            data=tickers_text.encode('utf-8'),
                            file_name=f"tickers_{selected_screener.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d')}.txt",
                            mime="text/plain",
                            use_container_width=True,
                            help="Download comma-separated list of unique tickers"
                        )

                        # Show preview
                        st.info(f"**{len(unique_tickers)} unique tickers** ready for export")
                        with st.expander("Preview tickers"):
                            st.code(tickers_text, language=None)

                st.info("💡 Tip: Use the search and filter options (including watchlist filter) in the Data Table tab before exporting")

                # Export stats
                st.markdown("---")
                st.write("**Export includes:**")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Transactions", len(export_df))
                with col2:
                    if ticker_col and ticker_col in export_df.columns:
                        st.metric("Unique Tickers", export_df[ticker_col].nunique())
                with col3:
                    if value_col and value_col in export_df.columns:
                        total = export_df[value_col].apply(OpenInsiderStreamlit.clean_currency).sum()
                        st.metric("Total Value", f"${total:,.0f}")

        else:
            st.warning("No data available for the selected criteria. Try adjusting your filters or time range.")

    else:
        # Welcome screen
        st.info("👆 Select a screener from the sidebar and click 'Fetch Data' to get started!")

        # Show screener descriptions
        st.subheader("Available Screeners")

        cols = st.columns(2)
        for idx, (name, info) in enumerate(OpenInsiderStreamlit.PRESET_SCREENERS.items()):
            with cols[idx % 2]:
                st.markdown(f"**{info['icon']} {name}**")
                st.caption(info['description'])

    # Footer
    st.markdown("---")
    st.caption("Data sourced from OpenInsider.com | Updates between 6:00 and 22:00 ET on U.S. business days")
    st.caption("⚠️ This tool is for educational purposes only. Always verify information independently.")


if __name__ == "__main__":
    main()
