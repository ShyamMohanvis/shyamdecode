"""
save_session.py — Authorized Session Capture (Zero Recording)
==============================================================
Opens a visible Chromium window ONLY for verified domains in VERIFIED_DOMAINS.
Authentication recording is strictly DISABLED.
Saves storage_state outside the repository (~/.shyam_decode/auth_states/)
with restricted file permissions.
"""

import argparse
import asyncio
import os
import subprocess
from pathlib import Path
from playwright.async_api import async_playwright

from browser_recorder import AUTH_STATE_DIR, assert_verified_url


def restrict_permissions(path: Path) -> None:
    """Restrict file permissions to current user only."""
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    if os.name == "nt":
        user = os.environ.get("USERNAME", "")
        if user:
            subprocess.run(
                ["icacls", str(path), "/inheritance:r", "/grant:r", f"{user}:(R,W)"],
                capture_output=True,
                check=False,
            )


async def save_session(url: str, name: str, wait_url_contains: str = "/app", timeout_s: int = 180, allow_domain: str = ""):
    extra = {allow_domain} if allow_domain else None
    assert_verified_url(url, extra)
    AUTH_STATE_DIR.mkdir(parents=True, exist_ok=True)
    state_path = AUTH_STATE_DIR / f"{name}_state.json"

    print(f"[Session] URL: {url}")
    print("[Session] Authentication recording is DISABLED.")
    print(f"[Session] Waiting up to {timeout_s}s for '{wait_url_contains}'...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=["--no-sandbox"])
        context = await browser.new_context(viewport={"width": 1280, "height": 860})
        page = await context.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)

        await page.wait_for_url(f"**{wait_url_contains}**", timeout=timeout_s * 1000)
        await page.wait_for_timeout(1500)
        await context.storage_state(path=str(state_path))
        restrict_permissions(state_path)
        print(f"[Session] Saved outside repo with restricted permissions -> {state_path}")
        await browser.close()
    return state_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--wait-url", default="/app")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--allow-domain", default="")
    args = parser.parse_args()
    asyncio.run(save_session(args.url, args.name, args.wait_url, args.timeout, args.allow_domain))
