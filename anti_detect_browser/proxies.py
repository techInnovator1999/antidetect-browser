from typing import Optional
from .utils import parse_proxy_url


def build_chrome_proxy_argument(proxy_url: Optional[str]) -> Optional[str]:
	if not proxy_url:
		return None
	scheme, _, _, hostport = parse_proxy_url(proxy_url)
	if not hostport:
		return None
	return f"{scheme}://{hostport}"
