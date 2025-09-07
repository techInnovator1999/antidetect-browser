import random
from dataclasses import dataclass
from typing import Dict, List, Optional


MODERN_DESKTOP_USER_AGENTS: List[str] = [
	# Sample recent stable/extended-stable-like user-agents; keep this list refreshed.
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
	"Mozilla/5.0 (Macintosh; Intel Mac OS X 13_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
	"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]

LOCALES = [
	"en-US,en;q=0.9",
	"en-GB,en;q=0.9",
	"de-DE,de;q=0.9,en;q=0.8",
	"fr-FR,fr;q=0.9,en;q=0.8",
	"es-ES,es;q=0.9,en;q=0.8",
]

TIMEZONES = [
	"America/New_York",
	"Europe/Berlin",
	"Europe/London",
	"Asia/Singapore",
	"America/Los_Angeles",
]

PLATFORMS = [
	"Windows",
	"macOS",
	"Linux",
]


@dataclass
class FingerprintProfile:
	user_agent: str
	accept_language: str
	timezone: str
	platform: str
	client_hints: Optional[Dict[str, str]] = None

	@staticmethod
	def random_desktop() -> "FingerprintProfile":
		ua = random.choice(MODERN_DESKTOP_USER_AGENTS)
		al = random.choice(LOCALES)
		tz = random.choice(TIMEZONES)
		pf = random.choice(PLATFORMS)
		# Minimal client hints alignment. In practice, keep versions consistent with UA.
		ch = {
			"sec-ch-ua": '"Chromium";v="124", "Google Chrome";v="124", ";Not A Brand";v="99"',
			"sec-ch-ua-mobile": "?0",
			"sec-ch-ua-platform": f'"{pf}"',
		}
		return FingerprintProfile(
			user_agent=ua,
			accept_language=al,
			timezone=tz,
			platform=pf,
			client_hints=ch,
		)
