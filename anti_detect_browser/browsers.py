import re
import subprocess
import sys
from typing import Optional, Tuple


def _run_get_output(cmd: list) -> Optional[str]:
	try:
		out = subprocess.check_output(cmd, stderr=subprocess.STDOUT)
		return out.decode("utf-8", errors="ignore").strip()
	except Exception:
		return None


def get_playwright_chromium_executable() -> Optional[str]:
	"""Return Playwright's Chromium executable path if available, else None.

	Requires Playwright to be installed and its Chromium downloaded.
	"""
	try:
		from playwright.sync_api import sync_playwright
		with sync_playwright() as p:
			# For Playwright Python, executable_path is available on BrowserType
			return p.chromium.executable_path
	except Exception:
		return None


def get_browser_version_from_executable(executable_path: str) -> Optional[str]:
	"""Invoke the browser with --version and parse a version string like '139.0.7258.155'."""
	version_out = _run_get_output([executable_path, "--version"]) or ""
	# Common formats: 'Chromium 139.0.7258.155', 'Google Chrome 139.0.7258.155'
	match = re.search(r"(\d+\.\d+\.\d+\.\d+)", version_out)
	if match:
		return match.group(1)
	return None


def get_major(version: str) -> Optional[str]:
	return version.split(".")[0] if version and "." in version else None


def find_portable_chromium() -> Optional[Tuple[str, str]]:
	"""Return (executable_path, version) for Playwright Chromium if available."""
	exe = get_playwright_chromium_executable()
	if not exe:
		return None
	ver = get_browser_version_from_executable(exe)
	if not ver:
		return None
	return exe, ver
