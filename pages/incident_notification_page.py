from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class IncidentNotificationPage(BasePage):

    def __init__(self, page: Page):
        super().__init__(page)
        self.notifications_tab = page.locator("//span[@class='tab-bar-title' and text()='Notification']")

        # ====== Incident Objects ======
        self.incident_object_gateway = page.locator("input[type='checkbox'][value='gateway']")
        self.incident_object_switch = page.locator("input[type='checkbox'][value='switch']")
        self.incident_object_ap = page.locator("input[type='checkbox'][value='ap']")
        self.incident_object_wired_client = page.locator("input[type='checkbox'][value='wiredClient']")
        self.incident_object_wireless_client = page.locator("input[type='checkbox'][value='wirelessClient']")

        # ====== Incident Categories ======
        self.incident_category_access = page.locator("input[type='checkbox'][value='access']")
        self.incident_category_authentication = page.locator("input[type='checkbox'][value='authentication']")
        self.incident_category_roaming = page.locator("input[type='checkbox'][value='roaming']")
        self.incident_category_wireless_network = page.locator("input[type='checkbox'][value='wirelessNetwork']")
        self.incident_category_wired_network = page.locator("input[type='checkbox'][value='wiredNetwork']")
        self.incident_category_link = page.locator("input[type='checkbox'][value='link']")
        self.incident_category_wan_and_services = page.locator("input[type='checkbox'][value='wanAndServices']")
        self.incident_category_device_status = page.locator("input[type='checkbox'][value='deviceStatus']")
        self.incident_category_security = page.locator("input[type='checkbox'][value='security']")

        # ====== Incident Levels ======
        self.incident_level_critical = page.locator("input[type='checkbox'][value='critical']")
        self.incident_level_error = page.locator("input[type='checkbox'][value='error']")
        self.incident_level_warning = page.locator("input[type='checkbox'][value='warning']")
        self.incident_level_info = page.locator("input[type='checkbox'][value='info']")

        # ====== Aggregation Time ======
        self.time_period_input = page.locator("#form_item_delay")
        self.time_period_error = page.locator(".ant-form-item-explain-error")
        
        # ====== Buttons ======
        self.apply_button = page.locator("a").filter(has_text="Apply")
        self.cancel_button = page.locator("a").filter(has_text="Cancel")
        

    def go_to_notifications(self):
        self.log.info("Opening Notification tab")
        self.notifications_tab.click()

    def _assert_checkbox(self, locator: Locator, label: str, expected: bool) -> None:
        state = "checked" if expected else "unchecked"
        self.log.info(f"Asserting '{label}' is {state}")
        try:
            if expected:
                expect(locator).to_be_checked()
            else:
                expect(locator).not_to_be_checked()
        except Exception as e:
            self.log.error(f"Assertion failed for '{label}': {e}")
            raise
        self.log.info(f"  ✔ PASS — '{label}' is {state}")

    # ====== Incident Objects ======
    def assert_email_alerts_gateway(self, expected: bool):
        self._assert_checkbox(self.incident_object_gateway, "Gateway", expected)

    def assert_email_alerts_switch(self, expected: bool):
        self._assert_checkbox(self.incident_object_switch, "Switch", expected)

    def assert_email_alerts_ap(self, expected: bool):
        self._assert_checkbox(self.incident_object_ap, "AP", expected)

    def assert_email_alerts_wired_client(self, expected: bool):
        self._assert_checkbox(self.incident_object_wired_client, "Wired Client", expected)

    def assert_email_alerts_wireless_client(self, expected: bool):
        self._assert_checkbox(self.incident_object_wireless_client, "Wireless Client", expected)

    # ====== Incident Categories ======
    def assert_incident_category_access(self, expected: bool):
        self._assert_checkbox(self.incident_category_access, "Category: Access", expected)

    def assert_incident_category_authentication(self, expected: bool):
        self._assert_checkbox(self.incident_category_authentication, "Category: Authentication", expected)

    def assert_incident_category_roaming(self, expected: bool):
        self._assert_checkbox(self.incident_category_roaming, "Category: Roaming", expected)

    def assert_incident_category_wireless_network(self, expected: bool):
        self._assert_checkbox(self.incident_category_wireless_network, "Category: Wireless Network", expected)

    def assert_incident_category_wired_network(self, expected: bool):
        self._assert_checkbox(self.incident_category_wired_network, "Category: Wired Network", expected)

    def assert_incident_category_link(self, expected: bool):
        self._assert_checkbox(self.incident_category_link, "Category: Link", expected)

    def assert_incident_category_wan_and_services(self, expected: bool):
        self._assert_checkbox(self.incident_category_wan_and_services, "Category: WAN and Services", expected)

    def assert_incident_category_device_status(self, expected: bool):
        self._assert_checkbox(self.incident_category_device_status, "Category: Device Status", expected)

    def assert_incident_category_security(self, expected: bool):
        self._assert_checkbox(self.incident_category_security, "Category: Security", expected)

    # ====== Incident Levels ======
    def assert_incident_level_critical(self, expected: bool):
        self._assert_checkbox(self.incident_level_critical, "Level: Critical", expected)

    def assert_incident_level_error(self, expected: bool):
        self._assert_checkbox(self.incident_level_error, "Level: Error", expected)

    def assert_incident_level_warning(self, expected: bool):
        self._assert_checkbox(self.incident_level_warning, "Level: Warning", expected)

    def assert_incident_level_info(self, expected: bool):
        self._assert_checkbox(self.incident_level_info, "Level: Info", expected)

    # ====== Aggregation Time ======
    def enter_time_period(self, value: str):
        self.log.info(f"Entering Time Period value: '{value}'")                
        self.time_period_input.click()
        self.time_period_input.clear()
        self.time_period_input.fill(value)        
        self.apply_button.click()

    def assert_time_period_error(self, expected_message: str):
        self.log.info(f"Asserting Time Period error: '{expected_message}'")
        try:
            expect(self.time_period_error).to_have_text(expected_message)
        except Exception as e:
            self.log.error(f"Assertion failed for Time Period error: {e}")
            raise
        self.log.info(f"  ✔ PASS — error message: '{expected_message}'")                    