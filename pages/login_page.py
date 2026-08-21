import os
import re
from playwright.sync_api import Page, expect
from utils.logger import get_logger


class LoginPage:

    def __init__(self, page: Page):
        self.page = page
        self.log = get_logger()
        self.username_input = page.get_by_placeholder("Username / TP-Link ID")
        self.password_input = page.get_by_role("textbox", name="Password")
        self.sign_in_button = page.get_by_role("link", name="Log in", exact=True).first

    def navigate(self):
        url = os.getenv("BASE_URL")
        self.log.info(f"Navigating to {url}")
        for attempt in range(1, 3):
            try:
                self.page.goto(url)
            except Exception:
                pass  # goto throws on hard network failure; fall through to check
            # Chromium error pages contain this text when the connection fails
            if not self.page.get_by_text("Connection Failed").is_visible(timeout=2000):
                return
            self.log.warning(f"Connection failed — retrying ({attempt}/3)")
        raise Exception(f"Failed to connect to {url} after 3 attempts")

    def sign_in(self):
        # wait briefly for the login form; if it never appears, the session is already valid
        try:
            self.username_input.wait_for(state="visible", timeout=5000)
        except Exception:
            self.log.info("Session restored — skipping sign in")
            return
        self.log.info(f"Signing in as {os.getenv('LOGIN_USERNAME')}")
        self.username_input.fill(os.getenv("LOGIN_USERNAME"))
        self.password_input.fill(os.getenv("LOGIN_PASSWORD"))
        self.sign_in_button.click()
        try:
            expect(self.page, "❌ Failed to sign in").to_have_url(re.compile("dashboardGlobal"))
        except Exception as e:
            self.log.error(f"Sign in failed: {e}")
            raise
        self.log.info("Sign in successful")
