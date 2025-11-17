# CLAUDE.md - AI Assistant Guide for OpenInsider Data Scraper

This document provides comprehensive guidance for AI assistants working with the OpenInsider Data Scraper codebase.

## Project Overview

**Purpose**: A robust Python scraper for collecting insider trading data from openinsider.com with multi-threading, caching, and configurable filtering capabilities.

**Tech Stack**:
- Python 3.8+ (Docker uses 3.11-slim)
- Core libraries: requests, BeautifulSoup4, pandas, PyYAML
- Supporting libraries: tqdm (progress bars), retry (retry logic), python-dotenv

**Key Features**:
- Multi-threaded concurrent data collection
- Intelligent caching system to reduce server load
- Configurable filters for transactions
- CSV and Parquet export formats
- Comprehensive logging with rotation
- Docker support for containerized deployment

## Repository Structure

```
openinsiderData/
├── openinsider_scraper.py    # Main scraper implementation
├── config.yaml               # Configuration file (user-specific paths)
├── requirements.txt          # Python dependencies
├── Dockerfile               # Docker containerization config
├── .gitignore              # Git ignore patterns
├── README.md               # User documentation
├── SECURITY.md             # Security policy and guidelines
├── CLAUDE.md               # This file
├── .cache/                 # Cache directory (gitignored)
├── data/                   # Output directory (gitignored)
└── *.log                   # Log files (gitignored)
```

## Architecture and Design Patterns

### Main Components

#### 1. ScraperConfig (dataclass)
**Location**: `openinsider_scraper.py:18-38`

Data class that holds all configuration parameters loaded from `config.yaml`. This provides type-safe access to configuration values throughout the application.

**Key Fields**:
- Output settings: `output_dir`, `output_file`, `output_format`
- Scraping settings: `start_year`, `start_month`, `max_workers`, `retry_attempts`, `timeout`
- Filter settings: `min_transaction_value`, `transaction_types`, `exclude_companies`, `include_companies`, `min_shares_traded`
- Logging settings: `log_level`, `log_file`, `rotate_logs`, `max_log_size`
- Cache settings: `cache_enabled`, `cache_dir`, `cache_max_age`

#### 2. OpenInsiderScraper (main class)
**Location**: `openinsider_scraper.py:40-254`

The core scraper class that orchestrates the entire data collection process.

**Key Methods**:
- `__init__(config_path)` - Initializes scraper with configuration
- `_load_config(config_path)` - Loads and validates YAML configuration
- `_setup_logging()` - Configures logging with rotation support
- `_setup_directories()` - Creates output and cache directories
- `_fetch_data(url)` - HTTP request with retry logic (decorated with @retry)
- `_get_cache_path(year, month)` - Returns cache file path for specific month
- `_is_cache_valid(cache_path)` - Checks if cached data is still fresh
- `_get_data_for_month(year, month)` - Scrapes data for a specific month (with caching)
- `_clean_numeric(value)` - Cleans and converts numeric strings to float
- `_apply_filters(data)` - Applies all configured filters to transaction data
- `scrape()` - Main entry point that coordinates the entire scraping process
- `_save_data(data)` - Saves collected data to CSV or Parquet

### Data Flow

1. **Initialization**: Load config → Setup logging → Create directories
2. **Scraping**: Generate month ranges → Parallel fetch via ThreadPoolExecutor → Parse HTML tables → Apply filters
3. **Caching**: Check cache validity → Load from cache if valid → Save to cache after fetch
4. **Output**: Collect all data → Convert to DataFrame → Save as CSV/Parquet

### Threading Model

The scraper uses `ThreadPoolExecutor` for concurrent month-by-month data fetching:
- **Location**: `openinsider_scraper.py:214-236`
- Number of workers controlled by `config.max_workers`
- Progress tracked using tqdm progress bar
- Each month is an independent task submitted to the executor

## Configuration Management

### config.yaml Structure

The configuration file uses YAML format with the following sections:

```yaml
output:
  directory: "/path/to/output"     # Absolute path recommended
  filename: "insider_trades.csv"    # Include extension
  format: "csv"                     # "csv" or "parquet"

scraping:
  start_year: 2024
  start_month: 1
  max_workers: 3                    # Adjust based on system resources
  retry_attempts: 3
  timeout: 30                       # HTTP timeout in seconds

filters:
  min_transaction_value: 0          # USD threshold
  transaction_types: []             # Empty = all types
  exclude_companies: []             # Ticker symbols to skip
  include_companies: []             # If set, ONLY these tickers
  min_shares_traded: 0              # Minimum share quantity

logging:
  level: "INFO"                     # DEBUG, INFO, WARNING, ERROR
  file: "openinsider.log"
  rotate_logs: true
  max_log_size: 10                  # MB

cache:
  enabled: true
  directory: ".cache"
  max_age: 24                       # Hours
```

**Important Notes**:
- The current config.yaml contains user-specific paths (`/Users/frantiseksuran/...`)
- When modifying, ensure output directory exists or can be created
- Empty lists for filters mean "no filtering" on that criterion
- `include_companies` takes precedence over `exclude_companies`

## Development Workflows

### Setting Up Development Environment

```bash
# Clone repository
git clone <repo-url>
cd openinsiderData

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Configure settings
# Edit config.yaml with appropriate paths
```

### Running the Scraper

```bash
# Standard execution
python openinsider_scraper.py

# With Docker
docker build -t openinsider-scraper .
docker run -v $(pwd)/data:/app/data openinsider-scraper
```

### Testing Changes

When making code changes, test with:
1. Limited date range (single month)
2. Reduced `max_workers` (e.g., 1-2)
3. Cache disabled initially to verify scraping logic
4. INFO or DEBUG logging level

## Code Conventions and Style

### Code Style
- Follows PEP 8 style guidelines
- Type hints used for function signatures (`typing` module)
- Docstrings present for class but minimal on methods (improvement opportunity)
- Private methods prefixed with underscore (`_method_name`)

### Naming Conventions
- Classes: PascalCase (`OpenInsiderScraper`, `ScraperConfig`)
- Methods/Functions: snake_case (`_get_data_for_month`)
- Constants: UPPER_SNAKE_CASE (not present but would follow this)
- Variables: snake_case

### Error Handling
- Uses `try-except` blocks around critical operations
- Errors logged via logging module, not print statements
- Retry decorator on HTTP requests (`@retry(tries=3, delay=2, backoff=2)`)
- Returns empty sets/data on failures to allow partial success

### Logging
- Logger name: 'openinsider'
- Format: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`
- Both file and console handlers configured
- Rotating file handler with 5 backup files

## Key Implementation Details

### Web Scraping Logic

**URL Pattern** (`openinsider_scraper.py:125`):
```
http://openinsider.com/screener?s=&o=&pl=&ph=&ll=&lh=&fd=-1&fdr={start_date}+-+{end_date}&td=0&...
```

The scraper:
1. Generates date ranges for each month
2. Constructs URL with date parameters
3. Fetches HTML page
4. Parses `<table class="tinytable">` element
5. Extracts data from `<tbody><tr><td>` cells

**Data Fields Extracted** (`openinsider_scraper.py:143-146`):
- transaction_date, trade_date, ticker, company_name
- owner_name, Title, transaction_type, last_price
- Qty, shares_held, Owned, Value

### Filtering Logic

Filters are applied sequentially (`openinsider_scraper.py:178-205`):
1. Transaction type check (if specified)
2. Excluded companies check
3. Included companies check (if specified, ONLY these pass)
4. Minimum transaction value check
5. Minimum shares traded check

**Filter Precedence**: include_companies > exclude_companies

### Numeric Cleaning

The `_clean_numeric()` method (`openinsider_scraper.py:163-176`) handles:
- Currency symbols: `$` removed
- Thousands separators: `,` removed
- Percentages: `%` converted (returned as 0.0)
- N/A values: 'n/a', 'new' → 0.0
- Invalid values: returns 0.0

### Caching Strategy

**Cache File Format**: JSON arrays of transaction tuples
**Cache Path**: `.cache/data_{year}_{month}.json`
**Validation**: Checks file age against `cache_max_age` in hours

Benefits:
- Reduces load on openinsider.com
- Faster re-runs during development
- Survives application restarts

## Docker Configuration

**Base Image**: `python:3.11-slim`
**Security Features**:
- Non-root user (`appuser`)
- Minimal system dependencies
- No-cache pip installs
- Health check configured

**Volumes**:
- `/app/data` - Output directory
- `/app/.cache` - Cache directory

**Entry Point**: `python openinsider_scraper.py`

## Common Tasks for AI Assistants

### 1. Adding New Filters

When adding a new filter:
1. Add field to `ScraperConfig` dataclass
2. Update `_load_config()` to read from YAML
3. Add filter logic to `_apply_filters()`
4. Update `config.yaml` with new section
5. Document in README.md

### 2. Supporting New Output Formats

To add new format (e.g., JSON, Excel):
1. Add library to `requirements.txt`
2. Extend `_save_data()` method with new format condition
3. Update config.yaml format options
4. Test with sample data

### 3. Modifying Date Ranges

Date range logic in `scrape()` method:
- `start_year` and `start_month` from config
- End date is current month/year
- Loop generates all months in range
- Modify this loop for custom ranges

### 4. Adjusting Retry Logic

Retry configuration on `_fetch_data()`:
- Decorator: `@retry(tries=3, delay=2, backoff=2)`
- Modify `tries`, `delay`, or `backoff` parameters
- Consider exponential backoff for rate limiting

### 5. Debugging Scraping Issues

Common debugging steps:
1. Set `log_level: DEBUG` in config
2. Reduce `max_workers` to 1
3. Disable cache temporarily
4. Test with single month
5. Check HTML structure hasn't changed on website
6. Verify network connectivity

## Important Considerations

### 1. Web Scraping Ethics
- Respects server load with configurable workers
- Implements caching to reduce requests
- No aggressive rate limiting bypass
- See disclaimer in README.md

### 2. Security
- No hardcoded credentials
- Logs rotated to prevent disk fill
- Docker runs as non-root user
- See SECURITY.md for reporting vulnerabilities

### 3. Data Quality
- Handles missing/malformed data gracefully
- Numeric cleaning prevents parsing errors
- Set-based deduplication in `_get_data_for_month()`
- Empty results logged but don't crash application

### 4. Performance
- Multi-threading provides significant speedup
- Cache reduces redundant network calls
- Parquet format recommended for large datasets
- Progress bar provides user feedback

### 5. Maintenance
- Dependencies should be kept updated
- Check for website structure changes periodically
- Monitor log files for errors
- Review cache size periodically

## File Locations Reference

| Purpose | Location | Notes |
|---------|----------|-------|
| Main script | `openinsider_scraper.py` | Single file implementation |
| Configuration | `config.yaml` | User-specific paths present |
| Dependencies | `requirements.txt` | Python 3.8+ compatible |
| Docker config | `Dockerfile` | Uses Python 3.11-slim |
| Git ignore | `.gitignore` | Excludes cache, data, logs |
| User docs | `README.md` | Installation and usage |
| Security policy | `SECURITY.md` | Vulnerability reporting |
| Output data | `data/` | Gitignored, configurable |
| Cache files | `.cache/` | Gitignored, JSON format |
| Log files | `*.log` | Gitignored, rotated |

## Transaction Type Reference

Available transaction types (from README.md):
- `P` - Purchase
- `S` - Sale
- `F` - Tax
- `D` - Disposition
- `G` - Gift
- `X` - Exercise
- `M` - Options Exercise
- `C` - Conversion
- `W` - Will/Inheritance
- `H` - Holdings
- `O` - Other

## Recent Changes and Evolution

Based on git history:
- **Recent**: Config and requirements adjustments (f4d95e3)
- **9 months ago**: German comments translated to English (fbc376e)
- **9 months ago**: Added `include_companies` filter (abd2d4d)
- **10 months ago**: Security updates (requests 2.32.2, SECURITY.md)

## Dependencies and Versions

```
requests==2.32.2           # HTTP library
beautifulsoup4==4.12.2     # HTML parsing
PyYAML==6.0.1             # YAML configuration
pandas==2.2               # Data manipulation
tqdm==4.66.1              # Progress bars
python-dotenv==1.0.0      # Environment variables
retry==0.9.2              # Retry decorator
```

## AI Assistant Best Practices

When working with this codebase:

1. **Always verify config.yaml paths** before running - they may be user-specific
2. **Test with small date ranges first** to avoid long-running operations
3. **Check logs for errors** after any scraping operation
4. **Use cache during development** to avoid repeated requests
5. **Follow existing code style** - underscore prefixes for private methods
6. **Add logging statements** for new features at appropriate levels
7. **Handle errors gracefully** - return empty data rather than crashing
8. **Update README.md** if adding user-facing features
9. **Consider thread safety** when modifying concurrent operations
10. **Respect the website** - don't increase workers excessively

## Questions to Ask Users

Before making significant changes:
- What date range should be scraped?
- Should cache be enabled or cleared?
- What output format is preferred (CSV vs Parquet)?
- Are there specific companies or transaction types to focus on?
- What is the available disk space for output?
- Should Docker or native Python be used?

## Troubleshooting Guide

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| No data scraped | Website structure changed | Inspect HTML, update parsing logic |
| Permission errors | Output directory not writable | Check paths, create directories |
| Timeout errors | Network issues or high workers | Reduce max_workers, increase timeout |
| Memory issues | Large date range | Use Parquet format, reduce workers |
| Import errors | Missing dependencies | Run `pip install -r requirements.txt` |
| Cache not working | Invalid directory | Check cache_dir exists and is writable |

---

**Last Updated**: 2025-11-17
**Codebase Version**: Based on commit f4d95e3
