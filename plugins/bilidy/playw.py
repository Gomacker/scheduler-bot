from pathlib import Path
from typing import Optional

from playwright.async_api import BrowserContext, async_playwright, ViewportSize

_context: Optional[BrowserContext] = None

async def __init_browser(**kwargs) -> BrowserContext:
    global _context
    p = await async_playwright().start()
    browser_data = Path('./browser')
    browser_data.mkdir(parents=True, exist_ok=True)

    viewport: ViewportSize = {'width': 375, 'height': 667}
    browser_context = await p.chromium.launch_persistent_context(
        browser_data,
        user_agent=(
            "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 "
            "(KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1 Edg/142.0.0.0"
        ),
        device_scale_factor=2,
        timeout=30 * 1000,
        viewport=viewport,
        **kwargs,
    )

    _context = browser_context
    return _context


async def get_context(**kwargs) -> BrowserContext:
    global _context
    if _context is None:
        return await __init_browser(**kwargs)
    return _context
