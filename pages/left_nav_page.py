import os
from playwright.sync_api import Page
from utils.logger import get_logger


class LeftNavPage:

    def __init__(self, page: Page):
        self.page = page
        self.log = get_logger()
        site_name = os.getenv("SITE_NAME")

        self.icon_name_select = page.locator(".ant-select-selection-search-input")
        self.target_site_option = page.get_by_role("option").get_by_text(site_name)
        self.incidents_menu = page.get_by_text("Incidents").first

    def switch_site_view(self):
        site_name = os.getenv("SITE_NAME")
        # skip if the site is already selected (restored from session state)
        if self.page.locator(f".ant-select-selection-item[title='{site_name}']").is_visible():
            self.log.info(f"Already on site '{site_name}' — skipping switch")
            return
        self.log.info(f"Switching to site view: {site_name}")
        self.icon_name_select.click()
        self.target_site_option.click()

    def go_to_incidents(self):
        self.log.info("Navigating to Incidents")
        self.incidents_menu.wait_for(state="visible")
        self.incidents_menu.click()
