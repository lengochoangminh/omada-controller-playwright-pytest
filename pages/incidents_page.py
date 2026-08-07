from playwright.sync_api import Page, expect
from pages.base_page import BasePage

class IncidentsPage(BasePage):

    def __init__(self, page: Page):
        super().__init__(page)
        self.settings_tab = page.get_by_text("Settings", exact=True)
        self.incident_analysis_tab = page.get_by_text("Incident Analysis", exact=True)

        # =========== Incidents Table ===========
        self.incidents_table = page.locator("tbody")
        self.page_size_trigger = page.locator("span").filter(has_text="/page").first
        self.select_all_checkbox = page.locator("thead .ant-checkbox-input")
        self.batch_delete_btn = page.get_by_text("Batch Delete")
        self.confirm_ok_btn = page.get_by_text("Confirm")

    def go_to_settings(self):
        self.log.info("Opening Incidents Settings tab")
        self.settings_tab.click()

    def select_page_size(self, size: int = 100):
        self.log.info(f"Setting page size to {size}")
        self.page_size_trigger.click()
        self.page.get_by_text(f"{size} /page").nth(0).click()
        
    def assert_incident_row(self, category: str, incident_name: str, incident_definition: str, incident_object: str, incident_level: str):
        self.log.info(f"Asserting incident row: [{category}] {incident_name}")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name)
        expect(row.locator("td").nth(0)).to_have_text(category)
        expect(row.locator("td").nth(1)).to_have_text(incident_name)
        expect(row.locator("td").nth(2)).to_contain_text(incident_definition)
        expect(row.locator("td").nth(3)).to_have_text(incident_object)
        expect(row.locator("td").nth(4)).to_have_text(incident_level)
        self.log.info(f"  ✔ PASS")

    def select_level_tab(self, level: str):
        self.log.info(f"Selecting level filter tab: {level}")        
        self.page.locator(f".level-status.{level.lower()}").nth(0).click()

    def assert_all_rows_have_level(self, level: str):
        self.log.info(f"Asserting all visible rows have level: {level}")
        # only consider rows with 5 cells and a non-empty incident name
        all_rows = self.incidents_table.locator("tr").all()
        rows = [
            r for r in all_rows
            if len(r.locator("td").all()) >= 5
            and r.locator("td").nth(1).inner_text().strip()
        ]
        if not rows:
            self.log.info(f"  No incidents found for level '{level}' — skipping assertion")
            return
        self.log.info(f"  Found {len(rows)} rows")
        for row in rows:
            try:
                expect(row.locator("td").nth(4)).to_have_text(level)
            except Exception as e:
                self.log.error(f"Level mismatch in row: {e}")
                raise
        self.log.info(f"  ✔ PASS — all {len(rows)} rows have level '{level}'")

    def toggle_incident(self, incident_name: str, enable: bool):
        action = "Enabling" if enable else "Disabling"
        self.log.info(f"{action} incident: {incident_name}")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name)
        switch = row.locator(".ant-switch")
        is_checked = switch.get_attribute("aria-checked") == "true"
        if enable != is_checked:
            switch.click()
        else:
            self.log.info(f"  Toggle already in desired state — skipping")

    def assert_incident_toggle_state(self, incident_name: str, enabled: bool):
        state = "enabled" if enabled else "disabled"
        self.log.info(f"Asserting incident '{incident_name}' toggle is {state}")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name)
        switch = row.locator(".ant-switch")
        expected_aria = "true" if enabled else "false"
        try:
            expect(switch).to_have_attribute("aria-checked", expected_aria)
        except Exception as e:
            self.log.error(f"Toggle state assertion failed: {e}")
            raise
        self.log.info(f"  ✔ PASS — toggle is {state}")

    def edit_incident_level(self, incident_name: str, level: str):
        self.log.info(f"Editing incident '{incident_name}' level to '{level}'")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name)
        row.locator(".icon-name-table-icon-edit").click()
                
        
        self.page.locator(".ant-select-selection-item > .level-text-wrap").click()
        self.page.locator(f".ant-select-item-option-content > .level-text-wrap > .level-status.{level.lower()}").click()        
        self.page.locator(".s-submit-part > .s-button.s-button-primary").click()                                                        

    def assert_incident_level(self, incident_name: str, level: str):
        self.log.info(f"Asserting incident '{incident_name}' level is '{level}'")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name)
        try:
            expect(row.locator("td").nth(4)).to_have_text(level)
        except Exception as e:
            self.log.error(f"Level assertion failed: {e}")
            raise
        self.log.info(f"  ✔ PASS — level is '{level}'")

    def get_row_count(self) -> int:
        all_rows = self.incidents_table.locator("tr").all()
        return len([
            r for r in all_rows
            if len(r.locator("td").all()) >= 5
            and r.locator("td").nth(1).inner_text().strip()
        ])

    def assert_row_count(self, expected: int):
        self.log.info(f"Asserting {expected} incident rows are displayed")
        all_rows = self.incidents_table.locator("tr").all()
        # reuse same filter as assert_all_rows_have_level: 5 cells, non-empty incident name
        rows = [
            r for r in all_rows
            if len(r.locator("td").all()) >= 5
            and r.locator("td").nth(1).inner_text().strip()
        ]
        actual = len(rows)
        try:
            assert actual == expected, f"Expected {expected} rows but got {actual}"
        except AssertionError as e:
            self.log.error(f"Row count assertion failed: {e}")
            raise
        self.log.info(f"  ✔ PASS — {actual} rows displayed")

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