"""Parsing utilities for StubHub IE scraper."""

import re
import logging
from typing import List, Dict, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from config import BASE_URL, SELECTORS

logger = logging.getLogger(__name__)


def extract_event_id(url: str) -> str:
    """Extract event ID from URL.

    Args:
        url: Event URL like /event-name/event/106794186/

    Returns:
        Event ID string or empty string if not found
    """
    match = re.search(r"/event/(\d+)", url)
    return match.group(1) if match else ""


def extract_category_from_url(url: str) -> str:
    """Extract category/performer name from URL.

    Args:
        url: URL like /chelsea-fc-tickets/performer/12847/

    Returns:
        Category name (e.g., "Chelsea FC")
    """
    # Try to extract from performer URL pattern
    match = re.search(r"/([^/]+)-tickets/performer/", url)
    if match:
        # Convert "chelsea-fc" to "Chelsea FC"
        name = match.group(1).replace("-", " ").title()
        return name

    # Try to extract from event URL pattern
    match = re.search(r"/([^/]+)/event/", url)
    if match:
        name = match.group(1).split("-tickets")[0].replace("-", " ").title()
        return name

    return "Unknown"


def parse_price(text: str) -> tuple:
    """Parse price text to extract amount and currency.

    Args:
        text: Price text like "from€64", "€150", "from €55", "us$82"

    Returns:
        Tuple of (price_amount, currency)
    """
    # Remove "from" prefix and whitespace
    text = text.lower().replace("from", "").strip()

    # Extract currency symbol and amount
    if "€" in text:
        currency = "EUR"
        # Extract just the number
        amount = re.sub(r"[^\d.]", "", text)
    elif "£" in text:
        currency = "GBP"
        amount = re.sub(r"[^\d.]", "", text)
    elif "$" in text or text.startswith("us"):
        currency = "USD"
        # Handle "us$82" or "us82" format
        amount = re.sub(r"[^\d.]", "", text)
    else:
        currency = "EUR"
        amount = re.sub(r"[^\d.]", "", text)

    return amount, currency


def parse_tickets_available(text: str) -> Optional[str]:
    """Extract tickets available count from text.

    Args:
        text: Text like "200+ tickets left" or "50 tickets"

    Returns:
        Tickets count string or None
    """
    match = re.search(r"(\d+\+?)\s*tickets?", text.lower())
    return match.group(1) if match else None


def parse_event_container(container_text: str) -> Dict:
    """Parse event data from container text.

    The container text format is typically:
    "30 DEC
    TUE
    19:30
    Chelsea FC vs AFC Bournemouth
    Stamford Bridge, London, England, GB
    Today
    200+ tickets left
    from€55"

    Args:
        container_text: Full text content of event container

    Returns:
        Dictionary with parsed event data
    """
    lines = [line.strip() for line in container_text.strip().split("\n") if line.strip()]

    result = {
        "date": "",
        "weekday": "",
        "time": "",
        "title": "",
        "venue": "",
        "location": "",
        "price": None,
        "currency": "EUR",
        "tickets_available": None,
        "status": None,
    }

    # The format is fairly consistent - parse by position and pattern
    for i, line in enumerate(lines):
        line_lower = line.lower()

        # Date pattern: "30 DEC" or "4 JAN 2026" or "30 Dec"
        if re.match(r"^\d{1,2}\s+[A-Za-z]{3}(\s+\d{4})?$", line, re.IGNORECASE):
            if not result["date"]:
                result["date"] = line

        # Weekday pattern: "TUE" or "Tue" or "Sun"
        elif re.match(r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun)$", line, re.IGNORECASE):
            if not result["weekday"]:
                result["weekday"] = line

        # Time pattern: "19:30" or "17:25"
        elif re.match(r"^\d{1,2}:\d{2}$", line):
            if not result["time"]:
                result["time"] = line

        # Price pattern: contains "from" and currency symbol
        elif ("€" in line or "£" in line or "$" in line):
            price, currency = parse_price(line)
            result["price"] = price
            result["currency"] = currency

        # Tickets available pattern
        elif "ticket" in line_lower:
            result["tickets_available"] = parse_tickets_available(line)

        # Status patterns: Today, Tomorrow, This week, Next week, etc.
        elif line_lower in ["today", "tomorrow", "this week", "this weekend", "next week", "in two weeks"]:
            result["status"] = line

        # Title pattern: usually contains "vs" or "-" for competition type
        elif " vs " in line.lower():
            if not result["title"]:
                result["title"] = line

        # Venue/Location: contains comma and location markers
        elif "," in line and any(
            loc in line for loc in ["UK", "GB", "Ireland", "IE", "England", "Scotland", "Wales",
                                    "London", "Manchester", "Liverpool", "Birmingham", "Leeds"]
        ):
            parts = line.split(",", 1)
            result["venue"] = parts[0].strip()
            result["location"] = parts[1].strip() if len(parts) > 1 else ""

    # If we still don't have a title, look for event name patterns
    if not result["title"]:
        for line in lines:
            # Skip already parsed fields
            if any([
                re.match(r"^\d{1,2}\s+[A-Za-z]{3}", line, re.IGNORECASE),
                re.match(r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun)$", line, re.IGNORECASE),
                re.match(r"^\d{1,2}:\d{2}$", line),
                "€" in line or "£" in line or "$" in line,
                "ticket" in line.lower(),
                line.lower() in ["today", "tomorrow", "this week", "this weekend", "next week", "in two weeks"],
                "," in line and result["venue"],
            ]):
                continue
            # Likely a title if it's a substantial string
            if len(line) > 5 and not result["title"]:
                result["title"] = line
                break

    return result


def parse_events(html: str, category: str = "") -> List[Dict]:
    """Parse events from HTML content.

    Args:
        html: HTML content of the page
        category: Category name for the events

    Returns:
        List of event dictionaries
    """
    soup = BeautifulSoup(html, "lxml")
    events = []
    seen_ids = set()

    # Find all event links
    event_links = soup.select(SELECTORS["event_link"])
    logger.info(f"Found {len(event_links)} event links")

    for link in event_links:
        try:
            href = link.get("href", "")
            if not href or "/event/" not in href:
                continue

            # Extract event ID
            event_id = extract_event_id(href)
            if not event_id or event_id in seen_ids:
                continue
            seen_ids.add(event_id)

            # Build full URL
            url = urljoin(BASE_URL, href)

            # Find the event card container by looking for parent with <time> element
            container = link
            for _ in range(10):
                parent = container.parent
                if parent is None:
                    break
                if parent.find("time"):
                    container = parent
                    break
                container = parent

            # Get container text for parsing
            container_text = container.get_text(separator="\n", strip=True)

            # Parse event data from container
            event_data = parse_event_container(container_text)

            # Add metadata
            event_data["url"] = url
            event_data["event_id"] = event_id
            event_data["category"] = category

            # Use link text as title if available and we don't have one
            if not event_data["title"] and link.get_text(strip=True):
                link_text = link.get_text(strip=True)
                # Only use if it looks like a title (not a date or price)
                if len(link_text) > 5 and not re.match(r"^\d", link_text):
                    event_data["title"] = link_text

            # Use URL to extract title if still not found
            if not event_data["title"]:
                # Extract from URL: /chelsea-fc-vs-afc-bournemouth-tickets-...
                url_match = re.search(r"/([^/]+)/event/", href)
                if url_match:
                    title_slug = url_match.group(1)
                    # Remove "-tickets-venue-date" suffix
                    title_slug = re.sub(r"-tickets.*$", "", title_slug)
                    event_data["title"] = title_slug.replace("-", " ").title()

            events.append(event_data)

        except Exception as e:
            logger.warning(f"Error parsing event: {e}")
            continue

    logger.info(f"Parsed {len(events)} unique events")
    return events
