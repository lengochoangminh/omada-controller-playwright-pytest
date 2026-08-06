from playwright.sync_api import Page, expect
from utils.logger import get_logger


class BasePage:

    def __init__(self, page: Page):
        self.page = page
        self.log = get_logger()

    def assert_toast_message(self, message: str = "Succeeded"):
        self.log.info(f"Asserting toast message: '{message}'")
        try:
            expect(self.page.locator(".ant-message-notice-content")).to_contain_text(message)
        except Exception as e:
            self.log.error(f"Toast assertion failed: {e}")
            raise
        self.log.info(f"  ✔ PASS — toast '{message}' displayed")
