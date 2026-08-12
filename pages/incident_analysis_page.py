from playwright.sync_api import Page, expect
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