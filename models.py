"""Data models for StubHub IE scraper."""

import csv
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, List


@dataclass
class Event:
    """Represents a StubHub event listing."""

    url: str
    title: str
    date: str  # e.g., "30 Dec"
    weekday: str  # e.g., "Tue"
    time: str  # e.g., "19:30"
    venue: str
    location: str  # e.g., "London, England, GB"
    price: Optional[str] = None  # e.g., "64" (without currency)
    currency: str = "EUR"
    tickets_available: Optional[str] = None  # e.g., "200+"
    status: Optional[str] = None  # e.g., "Today", "Tomorrow"
    event_id: str = ""
    category: str = ""
    date_scraped: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """Convert event to dictionary."""
        return asdict(self)


def export_to_csv(events: List[Event], filepath: str) -> None:
    """Export events to CSV file.

    Args:
        events: List of Event objects
        filepath: Output CSV file path
    """
    if not events:
        return

    fieldnames = [
        "url",
        "title",
        "date",
        "weekday",
        "time",
        "venue",
        "location",
        "price",
        "currency",
        "tickets_available",
        "status",
        "event_id",
        "category",
        "date_scraped",
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for event in events:
            writer.writerow(event.to_dict())
