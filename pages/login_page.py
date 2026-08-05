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
        self.sign_in_button = page.get_by_role("link", name="Log in")

    def navigate(self):
        url = os.getenv("BASE_URL")
        self.log.info(f"Navigating to {url}")
        self.page.goto(url)

    def sign_in(self):
        self.log.info(f"Signing in as {os.getenv('USERNAME')}")
        self.username_input.fill(os.getenv("USERNAME"))
        self.password_input.fill(os.getenv("PASSWORD"))
        self.sign_in_button.click()
        try:
            expect(self.page, "❌ Failed to sign in").to_have_url(re.compile("dashboardGlobal"))
        except Exception as e:
            self.log.error(f"Sign in failed: {e}")
            raise
        self.log.info("Sign in successful")
