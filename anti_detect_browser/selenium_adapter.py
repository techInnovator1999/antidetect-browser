from contextlib import contextmanager
from typing import Generator, Optional

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

from .proxies import build_chrome_proxy_argument
from .utils import choose_viewport
from .fingerprints.fingerprints import FingerprintProfile
from .browsers import find_portable_chromium, get_major


STEALTH_JS = r"""
// Hardened stealth overrides using Navigator.prototype to avoid ownProperty flags
(function(){
	const navProto = Navigator.prototype;
	try {
		Object.defineProperty(navProto, 'webdriver', { get: () => undefined, configurable: true });
	} catch(_){}

	// window.chrome mock
	try {
		if (!window.chrome) Object.defineProperty(window, 'chrome', { value: { runtime: {} }, configurable: false });
	} catch(_){ }

	// Permissions spoof
	try {
		const originalQuery = window.navigator.permissions && window.navigator.permissions.query;
		if (originalQuery) {
			window.navigator.permissions.query = (parameters) => (
				parameters && parameters.name === 'notifications'
					? Promise.resolve({ state: Notification.permission })
					: originalQuery(parameters)
			);
		}
	} catch(_){ }

	// Build a PluginArray-like object
	function makePluginArray(len) {
		const arr = [];
		for (let i = 0; i < len; i++) {
			arr.push({ name: 'Chrome PDF Plugin ' + i, filename: 'internal-' + i + '.pdf', description: 'Portable Document Format' });
		}
		Object.setPrototypeOf(arr, PluginArray.prototype);
		Object.defineProperty(arr, Symbol.toStringTag, { value: 'PluginArray' });
		Object.defineProperty(arr, 'length', { get: () => len });
		arr.item = function(i){ return this[i]; };
		arr.namedItem = function(name){ return this.find(p => p.name === name) || null; };
		return arr;
	}

	try {
		const pluginsValue = makePluginArray(3);
		Object.defineProperty(navProto, 'plugins', { get: () => pluginsValue, configurable: true });
	} catch(_){ }

	// Languages via prototype
	try {
		const langs = (window.__ad_langs && Array.isArray(window.__ad_langs)) ? window.__ad_langs : ['en-US','en'];
		Object.defineProperty(navProto, 'languages', { get: () => langs.slice(), configurable: true });
	} catch(_){ }

	// WebGL vendor/renderer spoof (fallback to ANGLE/NVIDIA-like)
	try {
		const getParameter = WebGLRenderingContext.prototype.getParameter;
		const UNMASKED_VENDOR_WEBGL = 0x9245;  // EXT_debug_renderer_info
		const UNMASKED_RENDERER_WEBGL = 0x9246;
		WebGLRenderingContext.prototype.getParameter = function(parameter){
			try {
				if (parameter === UNMASKED_VENDOR_WEBGL) return 'Google Inc. (Google)';
				if (parameter === UNMASKED_RENDERER_WEBGL) return 'ANGLE (NVIDIA GeForce GTX 1650 Direct3D11 vs_5_0 ps_5_0)';
			} catch(_) {}
			return getParameter.apply(this, arguments);
		};
		if (typeof WebGL2RenderingContext !== 'undefined') {
			const getParameter2 = WebGL2RenderingContext.prototype.getParameter;
			WebGL2RenderingContext.prototype.getParameter = function(parameter){
				try {
					if (parameter === UNMASKED_VENDOR_WEBGL) return 'Google Inc. (Google)';
					if (parameter === UNMASKED_RENDERER_WEBGL) return 'ANGLE (NVIDIA GeForce GTX 1650 Direct3D11 vs_5_0 ps_5_0)';
				} catch(_) {}
				return getParameter2.apply(this, arguments);
			};
		}
	} catch(_){ }
})();
"""


def _apply_stealth(driver, fingerprint: FingerprintProfile) -> None:
	# Provide languages list for injected script
	langs = [s.strip() for s in (fingerprint.accept_language or 'en-US,en').split(',')]
	driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
		"source": f"window.__ad_langs = {langs};"
	})
	# Inject comprehensive stealth script
	driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": STEALTH_JS})

	# Timezone override
	driver.execute_cdp_cmd("Emulation.setTimezoneOverride", {"timezoneId": fingerprint.timezone})

	# Accept-Language via headers and client hints
	headers = {"Accept-Language": fingerprint.accept_language}
	if fingerprint.client_hints:
		headers.update(fingerprint.client_hints)
	driver.execute_cdp_cmd("Network.setExtraHTTPHeaders", {"headers": headers})


@contextmanager

def launch_stealth_chromium(
	fingerprint: Optional[FingerprintProfile] = None,
	proxy_url: Optional[str] = None,
	headless: bool = True,
	user_data_dir: Optional[str] = None,
	version_main: Optional[int] = None,
	browser_executable_path: Optional[str] = None,
) -> Generator[webdriver.Chrome, None, None]:
	"""Context-managed Selenium Chrome with stealth and fingerprint.

	Tries Playwright's portable Chromium for cross-OS consistency.
	Falls back to system Chrome. Uses webdriver-manager to resolve driver.
	"""
	fingerprint = fingerprint or FingerprintProfile.random_desktop()

	options = Options()
	options.add_argument("--disable-blink-features=AutomationControlled")
	options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
	options.add_experimental_option("useAutomationExtension", False)
	options.add_argument("--disable-web-security")
	options.add_argument("--disable-features=IsolateOrigins,site-per-process")
	options.add_argument("--disable-dev-shm-usage")
	options.add_argument("--no-sandbox")
	options.add_argument("--disable-gpu")
	options.add_argument("--lang=en-US")
	options.add_argument(f"--user-agent={fingerprint.user_agent}")
	options.set_capability("goog:loggingPrefs", {"performance": "ALL"})

	if headless:
		options.add_argument("--headless=new")

	proxy_arg = build_chrome_proxy_argument(proxy_url)
	if proxy_arg:
		options.add_argument(f"--proxy-server={proxy_arg}")
	if user_data_dir:
		options.add_argument(f"--user-data-dir={user_data_dir}")

	binary_path = browser_executable_path
	major = str(version_main) if version_main is not None else None

	if not binary_path:
		portable = find_portable_chromium()
		if portable:
			binary_path, ver = portable
			major = major or get_major(ver)

	if binary_path:
		options.binary_location = binary_path

	service = ChromeService(ChromeDriverManager(driver_version=major).install()) if major else ChromeService(ChromeDriverManager().install())
	driver = webdriver.Chrome(service=service, options=options)
	try:
		width, height = choose_viewport()
		driver.set_window_size(width, height)
		driver.execute_cdp_cmd("Network.enable", {})
		_apply_stealth(driver, fingerprint)
		yield driver
	finally:
		driver.quit()
