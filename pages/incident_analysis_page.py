from datetime import datetime, timedelta, timezone

from playwright.sync_api import Page, expect

from api.open_api import Open_API
from conftest import page
from pages.base_page import BasePage

class IncidentAnalysisPage(BasePage):

    def __init__(self, page: Page):
        super().__init__(page)        
        self.incident_analysis_tab = page.get_by_text("Incident Analysis", exact=True)
        self.incidents_table = page.locator("tbody")
        
        self.select_all_checkbox = page.locator("thead .ant-checkbox-input")
        self.batch_delete_btn = page.get_by_text("Batch Delete")
        self.batch_resolve_btn = page.get_by_text("Batch Resolved")
        self.batch_ignore_btn = page.get_by_text("Batch Ignore")
        self.confirm_ok_btn = page.locator(".s-modal > .s-modal__footer > .footer-container > .confirm-btn > .s-button.s-button-primary").nth(1)
        
    def go_to_incident_analysis(self):
        self.log.info("Opening Incident Analysis tab")
        self.incident_analysis_tab.click()          
        
    # All / Ongoing / Unresolved / Resolved / Ignored
    def filter_by_status(self, status: str):                        
        self.log.info(f"Filtering incidents by status: {status}")        
        if status == "All":
            self.page.get_by_text(status, exact=True).nth(1).click()
        else:
            self.page.get_by_text(status, exact=True).first.click()
    
    # All / Critical / Error / Warning / Info
    def filter_by_level(self, level: str):
        self.log.info(f"Filtering incidents by level: {level}")
        self.page.locator(f".level-status.{level.lower()}").first.click()                   

    # "Overview", "Access", "Authentication", "Roaming", "Wireless Network", "Wired Network", "Link", "WAN & Services", "Device Status", "Security",    
    def filter_by_category_group(self, category_group: str):
        self.log.info(f"Selecting category group {category_group}")
        self.page.locator(".category-group > div > .content > span.text").get_by_text(category_group).click()

    def filter_by_sub_category_group(self, sub_category_group: str):
        self.log.info(f"Selecting sub-category group {sub_category_group}")
        self.page.locator(".subcategory-title").get_by_text(sub_category_group).click()
    
    def search_incidents(self, keyword: str):
        self.log.info(f"Searching incidents with keyword: {keyword}")
        search_input = self.page.locator("input[placeholder='Content, Device Name or MAC']")
        search_input.fill(keyword)
        search_input.press("Enter")
    
    def batch_select_incidents_by_name(self, incident_names: list[str]):                        
        self.log.info(f"Batch selecting incidents: {incident_names}")
        for name in incident_names:
            row = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").filter(has_text=name).first          
            try:
                row.locator(".ant-checkbox-input").check()
            except Exception as e:
                self.log.error(f"Failed to select incident '{name}': {e}")
                raise
            self.log.info(f"  Selected '{name}'")
        
    def batch_delete(self):
        self.log.info("Clicking Batch Delete")
        self.batch_delete_btn.click()
        self.log.info("Confirming deletion")
        self.confirm_ok_btn.click()
        
    def batch_resolve(self):
        self.log.info("Clicking Batch Resolved")
        self.batch_resolve_btn.click()
    
    def batch_ignore(self):
        self.log.info("Clicking Batch Ignore")
        self.batch_ignore_btn.click()
                
    def delete_last_30_days_incidents(self, site_id: str) -> None:
        """Delete all incidents from the past 30 days for the given site via Open API."""
        now = datetime.now(timezone.utc)
        start_time = int((now - timedelta(days=30)).replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000)
        end_time = int(now.replace(hour=23, minute=59, second=59, microsecond=999999).timestamp() * 1000)

        self.log.info("Cleaning up last 30 days incidents via API before proceeding with the test")
        with Open_API() as open_api:
            incidents = open_api.get_incidents(site_id, start_time, end_time, 50)
            if not incidents:
                self.log.info("No incidents found — skipping delete")
                return
            self.log.info(f"Found {len(incidents)} incident type(s) — deleting all statuses...")
            # status: 0=Unresolved, 1=Resolved, 2=Ignored, 3=Ongoing
            for status in (0, 1, 2, 3):
                open_api.delete_incidents(site_id, start_time, end_time, incidents, status=status)
                
    def get_row_count(self) -> int:
        all_rows = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").all()
        return all_rows.__len__()
    
    def get_incident_count_by_status(self, status: str) -> int:
        self.log.info(f"Getting incident count for status '{status}'")
        rows = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").all()
        count = sum(1 for row in rows if status in row.locator("td").nth(2).inner_text())
        self.log.info(f"  Found {count} '{status}' incidents in the table")
        return count    

    def select_page_size(self, size: int):
        self.log.info(f"Setting page size to {size}")
        self.page.locator("span").filter(has_text="/page").first.click()
        self.page.get_by_text(f"{size} /page").nth(0).click()
        self.page.wait_for_timeout(1000)  # Wait for the table to refresh after changing page size

    def go_to_page(self, page_number: int):
        self.log.info(f"Navigating to pagination page {page_number}")
        self.page.locator(f".ant-pagination-item.ant-pagination-item-{page_number}").click()
        self.page.wait_for_timeout(1000)  # Wait for the table to refresh after changing page

    def go_to_previous_page(self):
        self.log.info("Navigating to previous pagination page")
        self.page.locator(".anticon.anticon-left").click()    
        self.page.wait_for_timeout(1000)  # Wait for the table to refresh after changing page

    def sort_by_table_header(self, header: str, ascending: bool = True):                
        self.log.info(f"Sorting table by header '{header}'")
        header_locator = self.page.locator(f"th:has-text('{header}')")
        header_locator.click()
        
        # Determine which sorter should be active
        expected_selector = (
            ".ant-table-column-sorter-up.active" if ascending
            else ".ant-table-column-sorter-down.active"
        )
        # If not sorted correctly, click again
        if not self.page.locator(expected_selector).is_visible():
            header_locator.click()                
        
    def select_all_rows(self):
        self.log.info("Selecting all table rows")
        self.select_all_checkbox.check()
    
    def select_incident_by_name(self, incident_name: str):
        self.log.info(f"Clicking incident name '{incident_name}' to open detail page")
        self.page.get_by_text(incident_name).first.click()

    def select_affected_devices_by_incident_name(self, incident_name: str):
        self.log.info(f"Clicking 'Affected Devices' cell for incident '{incident_name}'")
        row = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").filter(has_text=incident_name).first
        try:
            expect(row).to_be_visible()
            row.locator("td").nth(7).click()    # Click the 8th cell (index 7) for Affected Devices in All filter
        except Exception as e:
            self.log.error(f"Failed to click Affected Devices for '{incident_name}': {e}")
            raise
        self.log.info(f"  ✅ PASS — Affected Devices cell clicked for '{incident_name}'")
        
    def select_affected_clients_by_incident_name(self, incident_name: str):
        self.log.info(f"Clicking 'Affected Clients' cell for incident '{incident_name}'")
        row = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").filter(has_text=incident_name).first
        try:
            expect(row).to_be_visible()
            row.locator("td").nth(8).click()    # Click the 9th cell (index 8) for Affected Clients in All filter
        except Exception as e:
            self.log.error(f"Failed to click Affected Clients for '{incident_name}': {e}")
            raise
        self.log.info(f"  ✅ PASS — Affected Clients cell clicked for '{incident_name}'")

    def select_incident_detail_affected_devices_tab(self):
        self.log.info("Clicking 'Affected Devices' tab in incident detail page")
        self.page.locator(".tab-bar-title").get_by_text("Affected Devices").click()
    
    def select_solve_incident_from_table(self, incident_name: str):
        self.log.info(f"Solving incident '{incident_name}'")
        row = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").filter(has_text=incident_name).first
        try:
            expect(row).to_be_visible()
            row.locator("td").last.hover()
            row.locator(".icon-name-table-icon-resolve").dispatch_event("click")            
        except Exception as e:
            self.log.error(f"Failed to solve incident '{incident_name}': {e}")
            raise
        self.log.info(f"  ✅ PASS — Incident '{incident_name}' solved")
        
    def select_ignore_incident_from_table(self, incident_name: str):
        self.log.info(f"Ignoring incident '{incident_name}'")
        row = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").filter(has_text=incident_name).first
        try:
            expect(row).to_be_visible()
            row.locator("td").last.hover()
            row.locator(".icon-name-table-icon-ignore").dispatch_event("click")            
        except Exception as e:
            self.log.error(f"Failed to ignore incident '{incident_name}': {e}")
            raise
        self.log.info(f"  ✅ PASS — Incident '{incident_name}' ignored")
        
    def close_incident_detail(self):
        self.log.info("Closing incident detail page")
        try:
            self.page.locator(".ant-drawer-close").click()
        except Exception as e:
            self.log.error(f"Failed to close incident detail page: {e}")
            raise
        self.log.info("  ✅ PASS — Incident detail page closed")
        
        
    def select_delete_incident_from_table(self, incident_name: str):
        self.log.info(f"Deleting incident '{incident_name}'")
        row = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").filter(has_text=incident_name).first
        try:
            expect(row).to_be_visible()
            row.locator("td").last.hover()
            row.locator(".icon-name-table-icon-delete").dispatch_event("click")  
            
            self.confirm_ok_btn.wait_for(state="visible", timeout=5000)                            
            self.confirm_ok_btn.click()            
        except Exception as e:
            self.log.error(f"Failed to delete incident '{incident_name}': {e}")
            raise
        self.log.info(f"  ✅ PASS — Incident '{incident_name}' deleted")
        
    def select_incident_detail_analysis(self, status: bool):
        self.log.info(f"Selecting 'Incident Analysis' check box in incident detail page with status '{status}'")
        checkbox = self.page.locator(".s-card-header-left .ant-checkbox-input")                            
        try:
            checkbox.check() if status else checkbox.uncheck()
        except Exception as e:
            self.log.error(f"Failed to set incident analysis checkbox to '{status}': {e}")
            raise
        self.log.info(f"  ✅ PASS — Incident analysis checkbox set to '{status}'")                

    def select_incident_detail_solve(self):
        self.log.info("Clicking 'Solve' button in incident detail page")
        try:
            self.page.locator(".s-card-header-right .s-button-content.s-button-space").get_by_text("Solve").click()
        except Exception as e:
            self.log.error(f"Failed to click 'Solve' button: {e}")
            raise                        
    
    def select_incident_detail_ignore(self):
        self.log.info("Clicking 'Ignore' button in incident detail page")
        try:
            self.page.locator(".s-card-header-right .s-button-content.s-button-space").get_by_text("Ignore").click()
        except Exception as e:
            self.log.error(f"Failed to click 'Ignore' button: {e}")
            raise
    
    def select_incident_detail_delete(self):
        self.log.info("Clicking 'Delete' button in incident detail page")
        try:
            self.page.locator(".s-card-header-right .s-button-content.s-button-space").get_by_text("Delete").click()
        except Exception as e:
            self.log.error(f"Failed to click 'Delete' button: {e}")
            raise
            
    def assert_row_count(self, expected: int):
        self.log.info(f"Asserting {expected} incident rows are displayed")
        actual = self.get_row_count()
        try:
            assert actual == expected, f"Expected {expected} rows but got {actual}"
        except AssertionError as e:
            self.log.error(f"Row count assertion failed: {e}")
            raise
        self.log.info(f"  ✅ PASS — {actual} rows displayed")

    def assert_incident_name_visible(self, incident_name: str):
        self.log.info(f"Asserting incident '{incident_name}' is visible in the table")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name)
        try:
            expect(row).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — '{incident_name}' not found in table: {e}")
            raise
        self.log.info(f"  ✅ PASS — '{incident_name}' is displayed")
        
    def assert_incident_name_not_visible(self, incident_name: str):
        self.log.info(f"Asserting incident '{incident_name}' is not visible in the table")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name)
        try:
            expect(row).not_to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — '{incident_name}' is still visible in table: {e}")
            raise
        self.log.info(f"  ✅ PASS — '{incident_name}' is not displayed")

    def assert_incident_status(self, incident_name: str, expected_status: str):
        self.log.info(f"Asserting incident '{incident_name}' has status '{expected_status}'")
        row = self.incidents_table.locator("tr").filter(has_text=incident_name).first
        try:
            expect(row).to_be_visible()
            expect(row.locator("td").nth(2)).to_contain_text(expected_status)
        except Exception as e:
            self.log.error(f"Assertion failed — '{incident_name}' status mismatch: {e}")
            raise
        self.log.info(f"  ✅ PASS — '{incident_name}' has status '{expected_status}'")

    def assert_status_tab_selected(self, status: str):
        self.log.info(f"Asserting status tab '{status}' is selected by default")
        active_tab = self.page.locator(f"//*[@class='ant-radio-button ant-radio-button-checked']/following-sibling::span[text()='{status}']")
        try:
            expect(active_tab).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — status tab '{status}' is not selected: {e}")
            raise
        self.log.info(f"  ✅ PASS — '{status}' tab is selected")

    def assert_date_picker_selected(self, value: str):
        self.log.info(f"Asserting date picker option '{value}' is selected by default")
        active_btn = self.page.locator(".config-date-picker .active, .date-picker-btn.active, button.active").filter(has_text=value)
        try:
            expect(active_btn).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — date picker option '{value}' is not active: {e}")
            raise
        self.log.info(f"  ✅ PASS — date picker '{value}' is selected")

    def assert_category_group_selected(self, category: str):
        self.log.info(f"Asserting category group '{category}' is selected by default")
        active_card = self.page.locator(".category-group > .selected > .content > span.text")
        try:
            expect(active_card).to_have_text(category)
        except Exception as e:
            self.log.error(f"Assertion failed — category group '{category}' is not selected: {e}")
            raise
        self.log.info(f"  ✅ PASS — category group '{category}' is selected")

    def assert_category_groups_order(self, expected_categories: list):
        self.log.info(f"Asserting {len(expected_categories)} category groups are displayed in order")
        category_labels = self.page.locator(".category-group > div > .content > span.text")
        try:
            expect(category_labels).to_have_count(len(expected_categories))
            for i, expected in enumerate(expected_categories):
                expect(category_labels.nth(i)).to_have_text(expected)
        except Exception as e:
            self.log.error(f"Assertion failed — category groups mismatch: {e}")
            raise
        self.log.info("  ✅ PASS — all category groups displayed in correct order")

    def assert_table_column_titles(self, expected_columns: list):
        self.log.info(f"Asserting table column titles in order: {expected_columns}")
        column_headers = self.page.locator("th.ant-table-cell")
        try:            
            expect(column_headers).to_have_count(len(expected_columns) + 1)     # First column is the row selector
            for i, expected in enumerate(expected_columns, start=1):                
                expect(column_headers.nth(i)).to_have_text(expected)
        except Exception as e:
            self.log.error(f"Assertion failed — column titles mismatch: {e}")
            raise
        self.log.info("  ✅ PASS — all column titles displayed in correct order")

    def assert_solve_action_button_displayed(self):
        self.log.info(f"Asserting 'Solve' action button in the Action column")
        first_row = self.incidents_table.locator(".icon-name-table-icon-resolve").first
        try:
            expect(first_row).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — 'Solve' action button not visible: {e}")
            raise        
        self.log.info("  ✅ PASS — 'Solve' action button is displayed in the Action column")
    
    def assert_ignore_action_button_displayed(self):
        self.log.info(f"Asserting 'Ignore' action button in the Action column")
        first_row = self.incidents_table.locator(".icon-name-table-icon-ignore").first
        try:
            expect(first_row).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — 'Ignore' action button not visible: {e}")
            raise        
        self.log.info("  ✅ PASS — 'Ignore' action button is displayed in the Action column")
    
    def assert_delete_action_button_displayed(self):
        self.log.info(f"Asserting 'Delete' action button in the Action column")
        first_row = self.incidents_table.locator(".icon-name-table-icon-delete").first
        try:
            expect(first_row).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — 'Delete' action button not visible: {e}")
            raise        
        self.log.info("  ✅ PASS — 'Delete' action button is displayed in the Action column")

    def assert_category_group_count(self, category: str, expected_count: int):
        self.log.info(f"Asserting category group '{category}' has incident count {expected_count}")
        count_locator = self.page.locator(
            f"//div[@class='category-group']//div[@class='content']/span[text()='{category}']/following-sibling::span"
        )
        try:
            expect(count_locator).to_have_text(str(expected_count))
        except Exception as e:
            self.log.error(f"Assertion failed — '{category}' count mismatch: {e}")
            raise
        self.log.info(f"  ✅ PASS — '{category}' has incident count {expected_count}")
        
    def assert_root_cause_analysis_displayed(self, expected_root_cause: str):
        self.log.info(f"Asserting root cause analysis displays '{expected_root_cause}'")
        root_cause_locator = self.page.locator(".content-body").get_by_text(expected_root_cause)
        try:
            expect(root_cause_locator).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — root cause analysis mismatch: {e}")
            raise
        self.log.info(f"  ✅ PASS — root cause analysis displays '{expected_root_cause}'")    

    def assert_column_sorted_by_last_occurred(self, ascending: bool = True):        
        rows = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").all()
        timestamps = []
        for row in rows:
            cell_text = row.locator("td").nth(3).inner_text().strip() 
            
            # Format: "Aug 18, 2026 08:30:00 am" — normalise AM/PM to uppercase for strptime
            dt = datetime.strptime(cell_text.upper(), "%b %d, %Y %I:%M:%S %p")
            timestamps.append(dt)

        expected = sorted(timestamps, reverse=not ascending)
        try:
            assert timestamps == expected, (
                f"Column 'Last Occurred' is not sorted {'ascending' if ascending else 'descending'}.\n"
                f"Actual:   {[str(t) for t in timestamps]}\n"
                f"Expected: {[str(t) for t in expected]}"
            )
        except AssertionError as e:
            self.log.error(f"Assertion failed — sort order mismatch: {e}")
            raise
        self.log.info(f"  ✅ PASS — column 'Last Occurred' is sorted {'ascending' if ascending else 'descending'}")

    def assert_all_rows_have_level(self, level: str):
        self.log.info(f"Asserting all table rows display level '{level}'")
        rows = self.incidents_table.locator("tr.ant-table-row.ant-table-row-level-0").all()                
        try:
            for row in rows:
                level_cell = row.locator("td").nth(1)                
                expect(level_cell).to_contain_text(level)
        except Exception as e:
            self.log.error(f"Assertion failed — not all rows have level '{level}': {e}")
            raise
        self.log.info(f"  ✅ PASS — all {len(rows)} rows display level '{level}'")    

    def assert_incident_detail_text(self, text: str):
        self.log.info(f"Asserting incident detail contains: {text!r}")                
        try:
            expect(self.page.locator(".s-card-content.card-wrapper > .content")).to_contain_text(text)
        except Exception as e:
            self.log.error(f"Assertion failed — detail text not found: {e}")
            raise
        self.log.info("  ✅ PASS — incident detail text is displayed")
    
    def assert_incident_detail_affected_devices_display(self, device_name: str):
        self.log.info(f"Asserting device name: {device_name} is displayed")                
        try:                        
            expect(self.page.locator(".ant-table-cell.table-content-device-name-after-icon .s-table-body-cell-content").get_by_text(device_name)).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — device name not found: {e}")
            raise
        self.log.info("  ✅ PASS — device name is displayed")        
        
    def assert_incident_detail_affected_devices_tab_selected(self):
        self.log.info(f"Asserting 'Affected Devices' tab is selected by default")
        active_tab = self.page.locator(".s-tabs__button.is-active[tab-key='InfluencingDeviceClient']")
        try:
            expect(active_tab).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — 'Affected Devices' tab is not selected: {e}")
            raise
        self.log.info(f"  ✅ PASS — 'Affected Devices' tab is selected")
        
    def assert_incident_detail_affected_clients_tab_selected(self):
        self.log.info(f"Asserting 'Affected Clients' tab is selected by default")
        active_tab = self.page.locator(".s-tabs__button.is-active[tab-key='IncidentDetail']")
        try:
            expect(active_tab).to_be_visible()
        except Exception as e:
            self.log.error(f"Assertion failed — 'Affected Clients' tab is not selected: {e}")
            raise
        self.log.info(f"  ✅ PASS — 'Affected Clients' tab is selected")
        