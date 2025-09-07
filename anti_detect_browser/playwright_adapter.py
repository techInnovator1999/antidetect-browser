from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

from playwright.async_api import async_playwright

from .fingerprints.fingerprints import FingerprintProfile


STEALTH_JS = r"""
// Basic evasions similar to Selenium
Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3] });
Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
"""


@asynccontextmanager
async def launch_stealth_chromium(
	fingerprint: Optional[FingerprintProfile] = None,
	proxy_url: Optional[str] = None,
	headless: bool = True,
	user_data_dir: Optional[str] = None,
) -> AsyncGenerator:
	fingerprint = fingerprint or FingerprintProfile.random_desktop()
	launch_args = {
		"channel": "chrome",
		"headless": headless,
	}
	if proxy_url:
		launch_args["proxy"] = {"server": proxy_url}

	async with async_playwright() as p:
		browser = await p.chromium.launch(**launch_args)
		context = await browser.new_context(
			user_agent=fingerprint.user_agent,
			locale=fingerprint.accept_language.split(",")[0],
			timezone_id=fingerprint.timezone,
			extra_http_headers=fingerprint.client_hints or {},
			viewport={"width": 1366, "height": 768},
		)
		await context.add_init_script(STEALTH_JS)
		page = await context.new_page()
		try:
			yield page
		finally:
			await context.close()
			await browser.close()
