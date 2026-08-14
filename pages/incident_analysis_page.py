from datetime import datetime, timezone

from playwright.sync_api import Page, expect

from api.open_api import Open_API
from pages.base_page import BasePage

class IncidentAnalysisPage(BasePage):

    def __init__(self, page: Page):
        super().__init__(page)        
        self.incident_analysis_tab = page.get_by_text("Incident Analysis", exact=True)
        self.incidents_table = page.locator("tbody")
        
        self.select_all_checkbox = page.locator("thead .ant-checkbox-input")
        self.batch_delete_btn = page.get_by_text("Batch Delete")
        self.confirm_ok_btn = page.get_by_text("Confirm")
        
    def go_to_incident_analysis(self):
        self.log.info("Opening Incident Analysis tab")
        self.incident_analysis_tab.click()      
        
    def filter_by_status(self, status: str):
        self.log.info(f"Filtering incidents by status: {status}")
        self.page.get_by_text(status, exact=True).click()

    def select_all_rows(self):
        self.log.info("Selecting all table rows")
        self.select_all_checkbox.check()

    def batch_delete(self):
        self.log.info("Clicking Batch Delete")
        self.batch_delete_btn.click()
        self.log.info("Confirming deletion")
        self.confirm_ok_btn.click()
        
    def get_row_count(self) -> int:
        all_rows = self.incidents_table.locator("tr").all()
        return len([
            r for r in all_rows
            if len(r.locator("td").all()) >= 5
            and r.locator("td").nth(1).inner_text().strip()
        ])

    def assert_incident_name_visible(self, incident_name: str):
        self.log.info(f"Asserting incident '{incident_name}' is visible in the table")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name)
        try:
            expect(row).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — '{incident_name}' not found in table: {e}")
            raise
        self.log.info(f"  ✔ PASS — '{incident_name}' is displayed")

    def assert_status_tab_selected(self, status: str):
        self.log.info(f"Asserting status tab '{status}' is selected by default")
        active_tab = self.page.locator(f"//*[@class='ant-radio-button ant-radio-button-checked']/following-sibling::span[text()='{status}']")
        try:
            expect(active_tab).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — status tab '{status}' is not selected: {e}")
            raise
        self.log.info(f"  ✔ PASS — '{status}' tab is selected")

    def assert_date_picker_selected(self, value: str):
        self.log.info(f"Asserting date picker option '{value}' is selected by default")
        active_btn = self.page.locator(".config-date-picker .active, .date-picker-btn.active, button.active").filter(has_text=value)
        try:
            expect(active_btn).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — date picker option '{value}' is not active: {e}")
            raise
        self.log.info(f"  ✔ PASS — date picker '{value}' is selected")

    def assert_category_group_selected(self, category: str):
        self.log.info(f"Asserting category group '{category}' is selected by default")
        active_card = self.page.locator(".category-group > .selected > .content > span.text")
        try:
            expect(active_card).to_have_text(category)
        except Exception as e:
            self.log.error(f"Assertion failed — category group '{category}' is not selected: {e}")
            raise
        self.log.info(f"  ✔ PASS — category group '{category}' is selected")

    def delete_today_incidents(self, site_id: str) -> None:
        """Delete all incidents recorded today for the given site via Open API."""
        now = datetime.now(timezone.utc)
        start_time = int(now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000)
        end_time = int(now.timestamp() * 1000)

        self.log.info("Cleaning up today's incidents via API before proceeding with the test")
        with Open_API() as open_api:
            incidents = open_api.get_incidents(site_id, start_time, end_time)
            if incidents:
                self.log.info(f"Found {len(incidents)} incident type(s) — deleting...")
                open_api.delete_incidents(site_id, start_time, end_time, incidents)
            else:
                self.log.info("No incidents found for today — skipping delete")