#!/usr/bin/env python3
"""CLI entry point for StubHub IE scraper."""

import argparse
import logging
import sys

from config import SCRAPINGANT_API_KEY, DEFAULT_CATEGORY_URL, DEFAULT_PAGES
from models import export_to_csv
from scraper import StubHubScraper


def setup_logging(verbose: bool = False) -> None:
    """Configure logging.

    Args:
        verbose: Enable debug logging if True
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()],
    )


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    parser = argparse.ArgumentParser(
        description="Scrape event listings from StubHub IE",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                              # Scrape Chelsea FC events (default)
  python main.py -o stubhub_events.csv        # Custom output file
  python main.py --pages 3                    # Click "See more" 3 times
  python main.py --url "https://www.stubhub.ie/liverpool-fc-tickets/performer/6065/"
  python main.py --limit 50                   # Limit to 50 events
  python main.py -v                           # Verbose logging
        """,
    )

    parser.add_argument(
        "--output",
        "-o",
        default="events.csv",
        help="Output CSV file path (default: events.csv)",
    )
    parser.add_argument(
        "--api-key",
        "-k",
        default=SCRAPINGANT_API_KEY,
        help="ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)",
    )
    parser.add_argument(
        "--url",
        "-u",
        default=DEFAULT_CATEGORY_URL,
        help="Performer/category URL to scrape",
    )
    parser.add_argument(
        "--pages",
        "-p",
        type=int,
        default=DEFAULT_PAGES,
        help=f"Number of 'See more' clicks for pagination (default: {DEFAULT_PAGES})",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of events to scrape",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging",
    )

    args = parser.parse_args()
    setup_logging(args.verbose)

    logger = logging.getLogger(__name__)

    # Validate API key
    if not args.api_key:
        logger.error(
            "ScrapingAnt API key is required. "
            "Set SCRAPINGANT_API_KEY env var or use --api-key option."
        )
        return 1

    logger.info(f"Starting StubHub IE scraper")
    logger.info(f"URL: {args.url}")
    logger.info(f"Pagination clicks: {args.pages}")

    # Create scraper and run
    scraper = StubHubScraper(api_key=args.api_key)
    events = scraper.scrape(
        url=args.url,
        pages=args.pages,
        limit=args.limit,
    )

    if not events:
        logger.warning("No events found")
        return 1

    # Export to CSV
    export_to_csv(events, args.output)
    logger.info(f"Exported {len(events)} events to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
