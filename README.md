# StubHub IE Scraper

A Python scraper for extracting event listings from [StubHub Ireland](https://www.stubhub.ie/), a popular secondary ticket marketplace for live events.

## Features

- Scrape event listings from any StubHub IE performer/category page
- JavaScript-based pagination via ScrapingAnt's browser rendering
- Export to CSV format
- Comprehensive event data extraction including dates, venues, prices, and ticket availability

## Installation

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

### Getting a ScrapingAnt API Key

This scraper uses the [ScrapingAnt API](https://scrapingant.com/) for reliable web scraping with JavaScript rendering.

1. Sign up for a free account at [https://app.scrapingant.com/signup](https://app.scrapingant.com/signup)
2. Get your API key from the dashboard
3. The free tier includes 10,000 API credits

**Note:** The free plan has a concurrency limit of 1 thread. For parallel scraping, consider upgrading to a paid plan.

### Setting the API Key

Set your ScrapingAnt API key as an environment variable:

```bash
export SCRAPINGANT_API_KEY="your_api_key_here"
```

Or pass it directly via command line:

```bash
python main.py --api-key "your_api_key_here"
```

## Usage

### Basic Usage

```bash
# Scrape Chelsea FC events (default)
python main.py

# Scrape to custom output file
python main.py --output stubhub_events.csv

# Click "See more" button 3 times for more events
python main.py --pages 3

# Scrape a different performer/team
python main.py --url "https://www.stubhub.ie/liverpool-fc-tickets/performer/6065/"

# Limit number of events
python main.py --limit 50

# Verbose logging
python main.py -v
```

### Command Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--output` | `-o` | Output CSV file path (default: events.csv) |
| `--api-key` | `-k` | ScrapingAnt API key |
| `--url` | `-u` | Performer/category URL to scrape |
| `--pages` | `-p` | Number of "See more" clicks for pagination (default: 2) |
| `--limit` | | Maximum number of events to scrape |
| `--verbose` | `-v` | Enable verbose logging |

## Output Fields

| Field | Description |
|-------|-------------|
| url | Event detail page URL |
| title | Event name (e.g., "Chelsea FC vs AFC Bournemouth") |
| date | Event date (e.g., "30 Dec") |
| weekday | Day of week (e.g., "Tue") |
| time | Event start time (e.g., "19:30") |
| venue | Venue name (e.g., "Stamford Bridge") |
| location | City, Country (e.g., "London, England, GB") |
| price | Ticket price (numeric value) |
| currency | Price currency (EUR, GBP, USD) |
| tickets_available | Available tickets count (e.g., "200+") |
| status | Event status (e.g., "Today", "Tomorrow") |
| event_id | Unique event identifier |
| category | Category/performer name |
| date_scraped | Timestamp when data was scraped |

## Supported Categories

The scraper works with any StubHub IE performer or category page, including:

- **Football**: Chelsea FC, Liverpool FC, Manchester United, Arsenal
- **Rugby**: Ireland, Leinster, Munster
- **Concerts**: Various artists and bands
- **Theatre**: West End shows, musicals

Simply provide the performer URL with the `--url` parameter.

## Project Structure

```
StubHubIEScraper/
├── main.py           # CLI entry point
├── scraper.py        # Main scraper class
├── models.py         # Event data model
├── utils.py          # Parsing utilities
├── config.py         # Configuration constants
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## How It Works

The scraper uses ScrapingAnt with browser rendering to:

1. Load the performer/category page with JavaScript execution
2. Click the "See more events" button to load additional events
3. Parse event cards from the DOM using CSS selectors
4. Extract structured data from each event listing

StubHub IE uses client-side pagination, so the scraper injects JavaScript to click the "See more" button multiple times to load all events.

## Requirements

- Python 3.8+
- ScrapingAnt API key

## License

MIT License
