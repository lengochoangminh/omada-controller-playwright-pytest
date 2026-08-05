from playwright.sync_api import Page, expect
from utils.logger import get_logger

class IncidentsPage:

    def __init__(self, page: Page):
        self.page = page
        self.log = get_logger()
        self.settings_tab = page.get_by_text("Settings", exact=True)
        
        # =========== Incidents Table ===========
        self.incidents_table = page.locator("tbody")
        self.page_size_trigger = page.locator("span").filter(has_text="/page").first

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