import os
import asyncio
from urllib.parse import urlparse
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.types import Image
from playwright.async_api import async_playwright

mcp = FastMCP("Sudipa Browser Agent")
TOKEN = os.environ.get("AGENT_API_TOKEN", "")
ALLOWED = {x.strip().lower() for x in os.environ.get(
    "ALLOWED_HOSTS", "facebook.com,m.facebook.com,www.facebook.com"
).split(",") if x.strip()}
PROFILE_DIR = os.environ.get("BROWSER_PROFILE_DIR", "/data/browser-profile")
_state = {"playwright": None, "context": None, "page": None}
_lock = asyncio.Lock()


def authorize(token: str):
    if not TOKEN or token != TOKEN:
        raise ValueError("Unauthorized: configure AGENT_API_TOKEN and provide the matching token.")


def check_url(url: str):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Only valid http/https URLs are allowed.")
    host = parsed.hostname.lower()
    if not any(host == d or host.endswith("." + d) for d in ALLOWED):
        raise ValueError(f"Host {host} is not allowed. Configure ALLOWED_HOSTS to add it.")
    return url


async def get_page():
    async with _lock:
        if _state["page"] is None:
            Path(PROFILE_DIR).mkdir(parents=True, exist_ok=True)
            pw = await async_playwright().start()
            context = await pw.chromium.launch_persistent_context(
                PROFILE_DIR, headless=True, args=["--no-sandbox"]
            )
            current = context.pages[0] if context.pages else await context.new_page()
            _state.update(playwright=pw, context=context, page=current)
        return _state["page"]


@mcp.tool()
async def open_url(token: str, url: str) -> str:
    """Open an allowed website."""
    authorize(token)
    p = await get_page()
    await p.goto(check_url(url), wait_until="domcontentloaded", timeout=60000)
    return f"Opened {p.url}\nTitle: {await p.title()}"


@mcp.tool()
async def get_page_text(token: str) -> str:
    """Read visible page text from the current tab."""
    authorize(token)
    p = await get_page()
    return (await p.locator("body").inner_text(timeout=15000))[:12000]


@mcp.tool()
async def take_screenshot(token: str) -> Image:
    """Capture the current page as an image."""
    authorize(token)
    p = await get_page()
    return Image(data=await p.screenshot(full_page=False), format="png")


@mcp.tool()
async def click_element(token: str, selector: str) -> str:
    """Click a CSS selector on the current page. Use only for user-authorized actions."""
    authorize(token)
    p = await get_page()
    await p.locator(selector).first.click(timeout=15000)
    return f"Clicked: {selector}"


@mcp.tool()
async def enter_text(token: str, selector: str, text: str) -> str:
    """Fill an ordinary form field. Never submit passwords or security codes through chat."""
    authorize(token)
    p = await get_page()
    await p.locator(selector).first.fill(text, timeout=15000)
    return f"Entered text in: {selector}"


@mcp.tool()
async def press_key(token: str, key: str) -> str:
    """Press a keyboard key on the current page."""
    authorize(token)
    p = await get_page()
    await p.keyboard.press(key)
    return f"Pressed: {key}"


@mcp.tool()
async def scroll_page(token: str, direction: str = "down") -> str:
    """Scroll the current page up or down."""
    authorize(token)
    if direction not in ("up", "down"):
        raise ValueError("direction must be up or down")
    p = await get_page()
    await p.mouse.wheel(0, 700 if direction == "down" else -700)
    return "Scrolled " + direction


@mcp.tool()
async def close_browser(token: str) -> str:
    """Close browser processes but retain the persistent profile."""
    authorize(token)
    async with _lock:
        if _state["context"]:
            await _state["context"].close()
        if _state["playwright"]:
            await _state["playwright"].stop()
        _state.update(playwright=None, context=None, page=None)
    return "Browser closed; saved profile retained."


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
