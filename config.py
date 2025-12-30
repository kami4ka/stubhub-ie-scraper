"""Configuration constants for StubHub IE scraper."""

import os

# ScrapingAnt API configuration
SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"
SCRAPINGANT_API_KEY = os.environ.get("SCRAPINGANT_API_KEY", "")

# Target URLs
BASE_URL = "https://www.stubhub.ie"
DEFAULT_CATEGORY_URL = f"{BASE_URL}/chelsea-fc-tickets/performer/12847/"

# JavaScript snippet to click "See more events" button multiple times
# %d is replaced with the number of clicks to perform
JS_CLICK_MORE = """
async function clickSeeMore(numClicks) {
    const delay = ms => new Promise(r => setTimeout(r, ms));

    // Wait for initial page load
    await delay(5000);

    for (let i = 0; i < numClicks; i++) {
        // Scroll down to load more button area
        window.scrollTo(0, document.body.scrollHeight);
        await delay(2000);

        // Find and click the "See more events" button specifically
        const buttons = Array.from(document.querySelectorAll('button'));
        let clicked = false;

        for (const btn of buttons) {
            const text = btn.textContent.trim().toLowerCase();
            // Match "see more events" specifically (not just "see more")
            if (text === 'see more events') {
                // Scroll to button and ensure it's visible
                btn.scrollIntoView({ behavior: 'instant', block: 'center' });
                await delay(1000);

                // Try multiple click methods
                btn.click();
                btn.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window }));

                // Wait for new content to load
                await delay(3000);
                clicked = true;
                break;
            }
        }

        if (!clicked) break;  // No more button found
    }

    // Final wait to ensure all content is loaded
    await delay(2000);
    return document.documentElement.outerHTML;
}
await clickSeeMore(%d);
"""

# JavaScript snippet to wait for events on initial page load
JS_WAIT_EVENTS = """
async function waitForEvents() {
    const delay = ms => new Promise(r => setTimeout(r, ms));

    // Wait for initial load
    await delay(3000);

    // Wait for event links to appear
    let attempts = 0;
    while (attempts < 10) {
        const links = document.querySelectorAll('a[href*="/event/"]');
        if (links.length > 0) {
            await delay(500);
            break;
        }
        await delay(500);
        attempts++;
    }

    return document.documentElement.outerHTML;
}
await waitForEvents();
"""

# CSS selectors for event extraction
SELECTORS = {
    "event_link": 'a[href*="/event/"]',
    "date_day": ".DateStamp__Day",
    "date_weekday": ".DateStamp__Weekday",
    "date_time": ".DateStamp__Time",
}

# Request settings
REQUEST_TIMEOUT = 120  # seconds (longer for JS execution)
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds
DEFAULT_PAGES = 2  # Number of "See more" clicks (pages) to perform
EVENTS_PER_PAGE = 25  # Approximate events per page load
