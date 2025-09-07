from anti_detect_browser.selenium_adapter import launch_stealth_chromium
from anti_detect_browser.fingerprints.fingerprints import FingerprintProfile


if __name__ == "__main__":
	fp = FingerprintProfile.random_desktop()
	with launch_stealth_chromium(fingerprint=fp, headless=False) as driver:
		driver.get("https://bot.sannysoft.com/")
		print("Title:", driver.title)
