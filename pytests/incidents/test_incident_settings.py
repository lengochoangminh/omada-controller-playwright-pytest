
from pytests.__init__ import *

INCIDENTS_CSV = Path.cwd() / "test_data" / "incidents.csv"

@pytest.mark.testlink_id("ES2128454")
@pytest.mark.BVT
def test_ES2128454__abnormal_setting_basic_check(page: Page):
    """
    Summary:
        Sign in to the Omada Controller, navigate to Incidents > Settings,
        and verify that every incident entry defined in test_data/incidents.csv
        is present in the Settings table with the correct Category, Incident Name,
        Incident Definition, Incident Object, and Incident Level.
    """
    
    log = get_logger()
    log.info("=== test_sign_in_bvt START ===")
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    incidents_page = IncidentSettingsPage(page)
    incidents_page.go_to_settings()
    incidents_page.select_page_size(100)

    with open(INCIDENTS_CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    log.info(f"Asserting {len(rows)} incidents from CSV")
    for row in rows:
        incidents_page.assert_incident_row(
            category=row["category"],
            incident_name=row["incident_name"],
            incident_definition=row["incident_definition"],
            incident_object=row["incident_object"],
            incident_level=row["incident_level"]
        )

    log.info(f"=== test_sign_in_bvt PASSED ({len(rows)} incidents verified) ===")    


@pytest.mark.testlink_id("ES2128455")
@pytest.mark.BVT
def test_ES2128455__abnormal_setting_filter(page: Page):
    """
    Summary:
        Verify that the user can filter incidents by Incident Level in the Settings tab.
        After selecting each level tab (Critical, Error, Warning, Info), assert that
        every row displayed in the table matches the selected level.
    """
    log = get_logger()
    log.info("=== test_ES2128455__abnormal_setting_filter START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    incidents_page = IncidentSettingsPage(page)
    incidents_page.go_to_settings()

    for level in ["Critical", "Error", "Warning", "Info"]:
        incidents_page.select_level_tab(level)
        incidents_page.select_page_size(100)
        incidents_page.assert_all_rows_have_level(level)

    log.info("=== test_ES2128455__abnormal_setting_filter PASSED ===")
    
    
@pytest.mark.testlink_id("ES2128456")
@pytest.mark.BVT
def test_ES2128456__abnormal_setting_disable_enable(page: Page):
    """
    Summary:
        Verify that abnormal events can be disabled and re-enabled in the Incidents > Settings tab.
        The test toggles OFF the incidents "DHCP address pool exhausted", asserts the "Succeeded" toast and the disabled toggle state for each, then reverts both back to ON.
        
    TODO The missing parts will be implemented after the event simulation is completed
        1. After Disable an exception event, trigger the corresponding event to verify that it will not appear on the Incident Analysis page.
        2. After re-enabling the exception event, trigger the corresponding event again to verify that it can be displayed correctly on the Incident Analysis page.

    """
    log = get_logger()
    log.info("=== test_ES2128456__abnormal_setting_disable_enable START ===")

    INCIDENT_NAME = "DHCP address pool exhausted"
    
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    incidents_page = IncidentSettingsPage(page)
    incidents_page.go_to_settings()
    # incidents_page.select_page_size(100)

    # Ensure known state before test — no toast assertion (idempotent, no click if already enabled)
    incidents_page.toggle_incident(INCIDENT_NAME, enable=True)    

    # Disable incidents
    incidents_page.toggle_incident(INCIDENT_NAME, enable=False)
    incidents_page.assert_toast_message()
    incidents_page.assert_incident_toggle_state(INCIDENT_NAME, enabled=False)
    
    # Revert incidents back to enabled
    incidents_page.toggle_incident(INCIDENT_NAME, enable=True)
    incidents_page.assert_toast_message()
    incidents_page.assert_incident_toggle_state(INCIDENT_NAME, enabled=True)

    log.info("=== test_ES2128456__abnormal_setting_disable_enable PASSED ===")
        

@pytest.mark.testlink_id("ES2128457")
@pytest.mark.BVT
def test_ES2128457__abnormal_setting_edit(page: Page):
    """
    Summary:
        Verify whether the alert level of an event edited on the Settings page is effective.
        The test opens the edit dialog for "Client failed to obtain IP", changes its level to
        "Critical", confirms the change, asserts the table reflects the new level, then reverts
        back to the original "Warning" level.
    """
    log = get_logger()
    log.info("=== test_ES2128457__abnormal_setting_edit START ===")

    INCIDENT_NAME = "Client failed to obtain IP"
    
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    incidents_page = IncidentSettingsPage(page)
    incidents_page.go_to_settings()
    incidents_page.select_page_size(100)

    # Ensure known starting state before the test body runs
    incidents_page.edit_incident_level(INCIDENT_NAME, "Warning")

    # Edit level to Critical and assert
    incidents_page.edit_incident_level(INCIDENT_NAME, "Critical")
    incidents_page.assert_toast_message()
    incidents_page.assert_incident_level(INCIDENT_NAME, "Critical")
        
    # Revert to original and assert
    incidents_page.edit_incident_level(INCIDENT_NAME, "Warning")        
    incidents_page.assert_toast_message()
    incidents_page.assert_incident_level(INCIDENT_NAME, "Warning")

    log.info("=== test_ES2128457__abnormal_setting_edit PASSED ===")

@pytest.mark.testlink_id("ES2128458")
@pytest.mark.BVT
def test_ES2128458__abnormal_setting_turn_page(page: Page):
    """
    Summary:
        Verify that the page flipping function of the Settings page list is working properly.
        The test cycles through each available page-size option (20, 30, 40, 50, 100, 10) and
        asserts that the number of incident rows displayed in the table matches the selected size.
        When 100/page is selected the full dataset (51 incidents) is shown, and when 10/page is
        selected only the first 10 rows of the first page are shown.
    """
    log = get_logger()
    log.info("=== test_ES2128458__abnormal_setting_turn_page START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    incidents_page = IncidentSettingsPage(page)
    incidents_page.go_to_settings()

    # (page_size, expected_row_count)
    cases = [(20, 20), (30, 30), (50, 50), (100, 51), (10, 10)]

    for size, expected in cases:
        incidents_page.select_page_size(size)
        incidents_page.assert_row_count(expected)

    log.info("=== test_ES2128458__abnormal_setting_turn_page PASSED ===")