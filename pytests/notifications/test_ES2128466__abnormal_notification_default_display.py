from pytests.__init__ import *

SITE_NAME = "Test_New_Site"


@pytest.mark.testlink_id("ES2128466")
@pytest.mark.BVT
def test_ES2128466__abnormal_notification_default_display(page: Page):
    """
    Summary:
        Verify to use Open API to create a new site, sign in, switch to that site,
        navigate to Incidents, and confirm the Notification tab is accessible.
    """
    log = get_logger()
    log.info("=== test_ES2128466__abnormal_notification_default_display START ===")

    api = Open_API()
    site_id = None
    try:
        site_id = api.create_site(
            name=SITE_NAME,
            region=os.getenv("SITE_REGION", "United States"),
            time_zone=os.getenv("SITE_TIMEZONE", "America/Los_Angeles"),
            scenario=os.getenv("SITE_SCENARIO", "Hotel"),
            device_username=os.getenv("DEVICE_USERNAME", "admin"),
            device_password=os.getenv("DEVICE_PASSWORD", "Tplink@123"),
        )
        log.info(f"Created site '{SITE_NAME}' — siteId: {site_id}")

        login_page = LoginPage(page)
        login_page.navigate()
        login_page.sign_in()

        left_nav_page = LeftNavPage(page)
        left_nav_page.switch_site_view(SITE_NAME)
        left_nav_page.go_to_incidents()

        incident_notification_page = IncidentNotificationPage(page)
        incident_notification_page.go_to_notifications()
        
        incident_notification_page.assert_email_alerts_gateway(True)
        incident_notification_page.assert_email_alerts_switch(True)
        incident_notification_page.assert_email_alerts_ap(True)
        incident_notification_page.assert_email_alerts_wired_client(True)
        incident_notification_page.assert_email_alerts_wireless_client(True)
        
        incident_notification_page.assert_incident_category_access(True)
        incident_notification_page.assert_incident_category_authentication(True)
        incident_notification_page.assert_incident_category_roaming(True)
        incident_notification_page.assert_incident_category_wireless_network(True)
        incident_notification_page.assert_incident_category_wired_network(True)
        incident_notification_page.assert_incident_category_link(True)
        incident_notification_page.assert_incident_category_wan_and_services(True)
        incident_notification_page.assert_incident_category_device_status(True)
        incident_notification_page.assert_incident_category_security(True)
        
        incident_notification_page.assert_incident_level_critical(True)
        incident_notification_page.assert_incident_level_error(True)
        incident_notification_page.assert_incident_level_warning(True)
        incident_notification_page.assert_incident_level_info(False)
        
        # page.wait_for_timeout(5000)  # Wait for 2 seconds to ensure the Notification tab is fully loaded

        log.info("=== test_ES2128466__abnormal_notification_default_display PASSED ===")

    finally:
        if site_id:
            api.delete_site(site_id)
            log.info(f"Cleaned up — deleted site '{SITE_NAME}' (siteId: {site_id})")
        api.close()
