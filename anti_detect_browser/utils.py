import random
from typing import Tuple


def choose_viewport(base: Tuple[int, int] = (1366, 768), jitter: int = 120) -> Tuple[int, int]:
	width = max(800, base[0] + random.randint(-jitter, jitter))
	height = max(600, base[1] + random.randint(-jitter, jitter))
	return width, height


def parse_proxy_url(proxy_url: str) -> Tuple[str, str, str, str]:
	"""Return (scheme, username, password, hostport). Missing parts are empty strings."""
	if not proxy_url:
		return "", "", "", ""
	# Very light parser; expects scheme://[user:pass@]host:port
	scheme_split = proxy_url.split("://", 1)
	scheme = scheme_split[0] if len(scheme_split) == 2 else "http"
	rest = scheme_split[1] if len(scheme_split) == 2 else scheme_split[0]
	creds_host = rest.split("@", 1)
	if len(creds_host) == 2:
		creds, hostport = creds_host
		if ":" in creds:
			username, password = creds.split(":", 1)
		else:
			username, password = creds, ""
	else:
		username = password = ""
		hostport = creds_host[0]
	return scheme, username, password, hostport
