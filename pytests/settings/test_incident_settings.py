
from pytests.__init__ import *

INCIDENTS_CSV = Path.cwd() / "test_data" / "incidents.csv"

@pytest.mark.testlink_id("ES2128454")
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

    incidents_page = IncidentsPage(page)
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
    
    # page.wait_for_timeout(2000)  # Wait for 2 seconds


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

    incidents_page = IncidentsPage(page)
    incidents_page.go_to_settings()

    for level in ["Critical", "Error", "Warning", "Info"]:
        incidents_page.select_level_tab(level)
        incidents_page.select_page_size(100)
        incidents_page.assert_all_rows_have_level(level)

    log.info("=== test_ES2128455__abnormal_setting_filter PASSED ===")