import asyncio

from anti_detect_browser.playwright_adapter import launch_stealth_chromium
from anti_detect_browser.fingerprints.fingerprints import FingerprintProfile


async def main():
	fp = FingerprintProfile.random_desktop()
	async with launch_stealth_chromium(fingerprint=fp, headless=True) as page:
		await page.goto("https://bot.sannysoft.com/")
		title = await page.title()
		print("Title:", title)


if __name__ == "__main__":
	asyncio.run(main())
