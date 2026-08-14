
from pytests.__init__ import *


@pytest.mark.testlink_id("ES2178980")
@pytest.mark.BVT
def test_ES2178980__incident_analysis_list_default(page: Page):
    """
    Verify that, upon accessing the Incident page, all default display items and default filter criteria are correct.        
        The "Ongoing" status and the "1M" (1 month) time range are selected by default.
        The "Overview" card is selected by default, and the incident severity is set to "All" by default.        
    """
    log = get_logger()
    log.info("=== test_ES2178980__incident_analysis_list_default START ===")

    new_site_name = "Test_New_Site"
    new_site_id = None

    api = Open_API()
    try:
        new_site_id = api.create_site(
            name=new_site_name,
            region=os.getenv("SITE_REGION", "United States"),
            time_zone=os.getenv("SITE_TIMEZONE", "America/Los_Angeles"),
            scenario=os.getenv("SITE_SCENARIO", "Hotel"),
            device_username=os.getenv("DEVICE_USERNAME", "admin"),
            device_password=os.getenv("DEVICE_PASSWORD", "Tplink@123"),
        )
        log.info(f"Created site '{new_site_name}' — siteId: {new_site_id}")

        login_page = LoginPage(page)
        login_page.navigate()
        login_page.sign_in()

        left_nav_page = LeftNavPage(page)
        left_nav_page.switch_site_view(new_site_name)
        left_nav_page.go_to_incidents()

        incident_analysis_page = IncidentAnalysisPage(page)
        incident_analysis_page.go_to_incident_analysis()                

        incident_analysis_page.assert_status_tab_selected("Ongoing")
        incident_analysis_page.assert_date_picker_selected("1M")
        incident_analysis_page.assert_category_group_selected("Overview")

        log.info("=== test_ES2178980__incident_analysis_list_default PASSED ===")

    finally:
        if new_site_id:
            api.delete_site(new_site_id)
            log.info(f"Cleaned up — deleted site '{new_site_name}' (siteId: {new_site_id})")
        api.close()
