"""Main scraper class for StubHub IE."""

import base64
import logging
import time
from typing import List, Optional

import requests

from config import (
    SCRAPINGANT_API_URL,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    RETRY_DELAY,
    DEFAULT_PAGES,
    BASE_URL,
    JS_WAIT_EVENTS,
    JS_CLICK_MORE,
)
from models import Event
from utils import parse_events, extract_category_from_url

logger = logging.getLogger(__name__)


class StubHubScraper:
    """Scraper for StubHub IE event listings."""

    def __init__(self, api_key: str):
        """Initialize scraper with API key.

        Args:
            api_key: ScrapingAnt API key
        """
        self.api_key = api_key
        self.session = requests.Session()

    def fetch_page(self, url: str, num_clicks: int = 0) -> Optional[str]:
        """Fetch page HTML via ScrapingAnt.

        Args:
            url: URL to fetch
            num_clicks: Number of "See more" button clicks to perform

        Returns:
            HTML content or None on failure
        """
        # Choose JS snippet based on whether we need pagination
        if num_clicks > 0:
            js_code = JS_CLICK_MORE % num_clicks
        else:
            js_code = JS_WAIT_EVENTS

        params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": "true",
            "js_snippet": base64.b64encode(js_code.encode()).decode(),
        }

        for attempt in range(MAX_RETRIES):
            try:
                logger.info(
                    f"Fetching {url} with {num_clicks} pagination clicks "
                    f"(attempt {attempt + 1}/{MAX_RETRIES})"
                )

                response = self.session.get(
                    SCRAPINGANT_API_URL,
                    params=params,
                    timeout=REQUEST_TIMEOUT,
                )

                if response.status_code == 200:
                    html = response.text
                    logger.info(f"Successfully fetched page ({len(html)} bytes)")
                    return html
                else:
                    logger.warning(
                        f"Request failed with status {response.status_code}: "
                        f"{response.text[:200]}"
                    )

            except requests.exceptions.Timeout:
                logger.warning(f"Request timed out (attempt {attempt + 1})")
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed: {e}")

            if attempt < MAX_RETRIES - 1:
                logger.info(f"Retrying in {RETRY_DELAY} seconds...")
                time.sleep(RETRY_DELAY)

        logger.error(f"Failed to fetch {url} after {MAX_RETRIES} attempts")
        return None

    def scrape(
        self,
        url: Optional[str] = None,
        pages: int = DEFAULT_PAGES,
        limit: Optional[int] = None,
    ) -> List[Event]:
        """Scrape events from StubHub IE.

        Args:
            url: URL to scrape (default: Chelsea FC)
            pages: Number of "See more" clicks to perform for pagination
            limit: Maximum number of events to return

        Returns:
            List of Event objects
        """
        if url is None:
            url = f"{BASE_URL}/chelsea-fc-tickets/performer/12847/"

        # Extract category from URL
        category = extract_category_from_url(url)
        logger.info(f"Scraping category: {category}")

        # Fetch page with pagination (all in one request)
        # The JS snippet will click "See more" multiple times
        html = self.fetch_page(url, num_clicks=pages)
        if not html:
            logger.error("Failed to fetch page")
            return []

        # Parse events
        event_dicts = parse_events(html, category=category)

        # Convert to Event objects
        all_events = []
        seen_ids = set()

        for event_data in event_dicts:
            event_id = event_data.get("event_id", "")
            if event_id and event_id not in seen_ids:
                seen_ids.add(event_id)
                all_events.append(Event(**event_data))

        logger.info(f"Scraped {len(all_events)} total events")

        # Apply limit if specified
        if limit and len(all_events) > limit:
            all_events = all_events[:limit]

        return all_events

    def scrape_multiple_categories(
        self,
        urls: List[str],
        pages: int = DEFAULT_PAGES,
    ) -> List[Event]:
        """Scrape events from multiple category URLs.

        Args:
            urls: List of category URLs to scrape
            pages: Number of pagination clicks per category

        Returns:
            Combined list of Event objects
        """
        all_events = []

        for url in urls:
            logger.info(f"Scraping: {url}")
            events = self.scrape(url=url, pages=pages)
            all_events.extend(events)

            # Brief delay between categories
            if url != urls[-1]:
                time.sleep(2)

        logger.info(f"Total events scraped: {len(all_events)}")
        return all_events
