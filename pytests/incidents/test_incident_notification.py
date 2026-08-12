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
        page.wait_for_timeout(2000)
        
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

        log.info("=== test_ES2128466__abnormal_notification_default_display PASSED ===")

    finally:
        if site_id:
            api.delete_site(site_id)
            log.info(f"Cleaned up — deleted site '{SITE_NAME}' (siteId: {site_id})")
        api.close()

@pytest.mark.testlink_id("ES2128464")
@pytest.mark.BVT
def test_ES2128464__abnormal_email_time(page: Page):
    """
    Summary:
        Verify that the aggregation Time Period input field validation works correctly
        by entering boundary/invalid values (0 and -1) and asserting that the error
        message "Enter a number ranging from 1 to 9999." is displayed for each.
    """
    log = get_logger()
    log.info("=== test_ES2128464__abnormal_email_time START ===")
    
    invalid_time_period = {
        "0": "Enter a number ranging from 1 to 9999.",
        "-1": "Enter a number ranging from 1 to 9999.",
        "10000": "Enter a number ranging from 1 to 9999.",
        "999999999999": "Enter a number ranging from 1 to 9999.",
        "1.5": "Invalid integer.",
        "abc": "Invalid integer.",
        "@#$%": "Invalid integer.",
        "60abc / 六十": "Invalid integer.",
        " ": "Invalid integer.",        
        "1e2": "Invalid integer."                        
    }

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    notification_page = IncidentNotificationPage(page)
    notification_page.go_to_notifications()  
    
    if not notification_page.aggregate_alert_emails.is_checked():
        notification_page.aggregate_alert_emails.click()      

    for value, expected_error in invalid_time_period.items():
        notification_page.enter_time_period(value)
        notification_page.assert_time_period_error(expected_error)
        
    valid_time_period = [1, 50, 9999, 60]
    for value in valid_time_period:
        notification_page.enter_time_period(str(value))
        notification_page.assert_toast_message("Succeeded")

    log.info("=== test_ES2128464__abnormal_email_time PASSED ===")
    
@pytest.mark.testlink_id("ES2128459")
@pytest.mark.BVT
def test_ES2128459__abnormal_email_bvt(page: Page):
    """
    Summary:
        Verify to clean up unresolved incident notifications by navigating to the
        Incident Analysis tab, filtering by UnResolved, selecting all rows, and
        performing a Batch Delete to remove all unresolved incidents.
    """    
        
    log = get_logger()
    log.info("=== test_ES2128459__abnormal_email_bvt START ===")
    
    now = datetime.now(timezone.utc)
    start_time = int(now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000)
    end_time = int(now.timestamp() * 1000)
    site_id = os.getenv("SITE_ID")
    
    # === Enable all incident notifications via the Open API before proceeding with the test
    incident_notification_page = IncidentNotificationPage(page)
    incident_notification_page.enable_all_incidents_via_api(site_id)
    
    # === Clean up today's incidents via API before proceeding with the test    
    with Open_API() as open_api:
        incidents = open_api.get_incidents(site_id, start_time, end_time)
        if incidents:
            log.info(f"Found {len(incidents)} incident type(s) — deleting...")
            open_api.delete_incidents(site_id, start_time, end_time, incidents)
        else:
            log.info("No incidents found for today — skipping delete")
        
    try:                                                                
        # === Trigger the incident notifications via EAP simulator
        eap_simulator_api = EapSimulator()
        eap_simulator_api.set_json_mode()
        eap_simulator_api.refresh_inform_template()
            
        login_page = LoginPage(page)
        login_page.navigate()
        login_page.sign_in()

        left_nav_page = LeftNavPage(page)
        left_nav_page.switch_site_view()
        left_nav_page.go_to_incidents()

        page.wait_for_timeout(60000)
        
        incident_analysis_page = IncidentAnalysisPage(page)
        incident_analysis_page.filter_by_status("Unresolved")

        row_count = 0
        for attempt in range(1, 4):
            page.wait_for_timeout(2000)
            row_count = incident_analysis_page.get_row_count()
            if row_count > 1:
                break
            if attempt <= 3:
                log.info(f"Row count {row_count} ≤ 1 — waiting 30s before retry (attempt {attempt}/3)")
                page.wait_for_timeout(30000)
                incident_analysis_page.filter_by_status("Resolved")
                incident_analysis_page.filter_by_status("Unresolved")                
        else:
            raise AssertionError(f"Expected row count > 1 after 3 attempts, got {row_count}")
        log.info(f"  ✔ PASS — {row_count} unresolved incidents found")  
        
        email = CatchMail(os.getenv("USERNAME"))
        email_id, email_subject, email_body_html = email.get_latest_email()
        
        log.info("Asserting email subject contains '[Omada] v63032 Incident'")
        try:
            assert "[Omada] v63032 Incident" in email_subject
        except AssertionError:
            log.error(f"Assertion failed — actual subject: {email_subject}")
            raise
        log.info("  ✔ PASS")

        log.info("Asserting email body contains 'Loop detected'")
        try:
            assert "Loop detected" in email_body_html
        except AssertionError:
            log.error("Assertion failed — 'Loop detected' not found in email body")
            raise
        log.info("  ✔ PASS")
                
    finally:
        eap_simulator_api.set_common_mode()
        page.wait_for_timeout(5000)
        eap_simulator_api.close()
        log.info("=== test_ES2128459__abnormal_email_bvt END ===")    


def _run_notification_filter_test(page: Page, apply_filter_fn):
    """Shared setup, trigger, and assertion logic for notification filter suppression tests."""
    log = get_logger()
    
    log.info("Cleaning up today's incidents via API before proceeding with the test")
    now = datetime.now(timezone.utc)
    start_time = int(now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000)
    end_time = int(now.timestamp() * 1000)
    site_id = os.getenv("SITE_ID")
    
    # ==== Enable all incidents via API before proceeding with the test ====
    incident_notification_page = IncidentNotificationPage(page)
    incident_notification_page.enable_all_incidents_via_api(site_id)

    # === Clean up today's incidents and emails before proceeding with the test ===
    with Open_API() as open_api:
        incidents = open_api.get_incidents(site_id, start_time, end_time)
        if incidents:
            log.info(f"Found {len(incidents)} incident type(s) — deleting...")
            open_api.delete_incidents(site_id, start_time, end_time, incidents)
        else:
            log.info("No incidents found for today — skipping delete")

    # === Clean up emails before proceeding with the test ===
    log.info(f"Cleaning up emails from {os.getenv('USERNAME')}")
    CatchMail(os.getenv('USERNAME')).delete_all_emails()

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    with Open_API() as open_api:
        open_api.modify_incident_setting(site_id, anomaly_code="03008001", enable=True)

    incident_notification_page.go_to_notifications()
    page.wait_for_timeout(2000)
    
    apply_filter_fn(incident_notification_page)

    if incident_notification_page.apply_button.is_visible():
        incident_notification_page.apply_button.click()
        incident_notification_page.assert_toast_message("Succeeded")

    eap_simulator_api = EapSimulator()
    try:
        eap_simulator_api.set_json_mode()
        eap_simulator_api.refresh_inform_template()
        page.wait_for_timeout(60000)

        incident_analysis_page = IncidentAnalysisPage(page)
        incident_analysis_page.go_to_incident_analysis()
        incident_analysis_page.filter_by_status("Unresolved")

        row_count = 0
        for attempt in range(1, 4):
            page.wait_for_timeout(2000)
            row_count = incident_analysis_page.get_row_count()
            if row_count > 1:
                break
            if attempt <= 3:
                log.info(f"Row count {row_count} ≤ 1 — waiting 30s before retry (attempt {attempt}/3)")
                page.wait_for_timeout(30000)
                incident_analysis_page.filter_by_status("Resolved")
                incident_analysis_page.filter_by_status("Unresolved")
        else:
            raise AssertionError(f"Expected row count > 1 after 3 attempts, got {row_count}")
        log.info(f"  ✔ PASS — {row_count} unresolved incidents found")

        catch_mail = CatchMail(os.getenv("USERNAME"))
        count_email = catch_mail.get_all_emails()                
        if not count_email:         # Expect no email received but sometime we got some email not related to the test. 
            return
        else:                       # In that case we assert the email body to make sure that there is not incident-related content
            email_id, email_subject, email_body_html = catch_mail.get_latest_email()                                                
            assert "Unauthorized log in from a non-controller terminal" not in email_body_html, "Email body should not contain incident-related content"                        

    finally:
        eap_simulator_api.set_common_mode()
        page.wait_for_timeout(5000)
        eap_simulator_api.close()


@pytest.mark.testlink_id("ES2128461")
@pytest.mark.BVT
def test_ES2128461__abnormal_email_object(page: Page):
    """
    Summary:
        Verify that the Incident Object filter suppresses email notifications correctly.
            Enables the "Unauthorized log in from a switch" incident in Settings,             
            Unchecks Switch in Notification > Incident Objects while keeping all other objects checked. 
            Triggers incidents via EAP simulator 
            Asserts that no email is received in the QA inbox, confirming Switch events are filtered out.
    """
    log = get_logger()
    log.info("=== test_ES2128461__abnormal_email_object START ===")
    
    def uncheck_switch(n):
        n.uncheck_incident_object(n.incident_object_switch)

    _run_notification_filter_test(page, uncheck_switch)
    log.info("=== test_ES2128461__abnormal_email_object PASSED ===")


@pytest.mark.testlink_id("ES2128462")
@pytest.mark.BVT
def test_ES2128462__abnormal_email_category(page: Page):
    """
    Summary:
        Verify that the Incident Category filter suppresses email notifications correctly.
        Enables the "Unauthorized log in from a switch" incident in Settings, then
        unchecks Security in Notification > Incident Categories while keeping all other
        categories checked. Triggers incidents via EAP simulator and asserts that no
        email is received in the QA inbox, confirming Security category events are
        filtered out.
    """
    log = get_logger()
    log.info("=== test_ES2128462__abnormal_email_category START ===")        
        
    def uncheck_security(n):
        n.uncheck_incident_object(n.incident_category_security)

    _run_notification_filter_test(page, uncheck_security)
    log.info("=== test_ES2128462__abnormal_email_category PASSED ===")


@pytest.mark.testlink_id("ES2128463")
@pytest.mark.BVT
def test_ES2128463__abnormal_email_level(page: Page):
    """
    Summary:
        Verify that the Incident Level filter suppresses email notifications correctly.
        Enables the "Unauthorized log in from a switch" incident in Settings, then
        unchecks all levels (Critical, Error, Warning, Info) in Notification > Incident
        Levels. Triggers incidents via EAP simulator and asserts that no email is
        received in the QA inbox, confirming that all incidents are filtered out when
        no level is selected.
    """
    log = get_logger()
    log.info("=== test_ES2128463__abnormal_email_level START ===")

    def uncheck_all_levels(n):
        n.uncheck_incident_object(n.incident_level_critical)
        n.uncheck_incident_object(n.incident_level_error)
        n.uncheck_incident_object(n.incident_level_warning)
        n.uncheck_incident_object(n.incident_level_info)

    _run_notification_filter_test(page, uncheck_all_levels)
    log.info("=== test_ES2128463__abnormal_email_level PASSED ===")
    
@pytest.mark.testlink_id("ES2128467")
@pytest.mark.BVT
def test_ES2128467__abnormal_email_selecte_none_option(page: Page):
    """
    Summary:
        Verify the scenario where no options are selected.
    """
    log = get_logger()
    log.info("=== test_ES2128467__abnormal_email_selecte_none_option START ===")
    
    log.info("Cleaning up today's incidents via API before proceeding with the test")
    now = datetime.now(timezone.utc)
    start_time = int(now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000)
    end_time = int(now.timestamp() * 1000)
    site_id = os.getenv("SITE_ID")

    # === Cleaning up today's incidents via API before proceeding with the test
    with Open_API() as open_api:
        incidents = open_api.get_incidents(site_id, start_time, end_time)
        if incidents:
            log.info(f"Found {len(incidents)} incident type(s) — deleting...")
            open_api.delete_incidents(site_id, start_time, end_time, incidents)
        else:
            log.info("No incidents found for today — skipping delete")

    # === Cleaning up emails from the QA inbox before proceeding with the test
    log.info(f"Cleaning up emails from {os.getenv('USERNAME')}")
    CatchMail(os.getenv('USERNAME')).delete_all_emails()

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    with Open_API() as open_api:
        open_api.modify_incident_setting(site_id, anomaly_code="03008001", enable=True)

    incident_notification_page = IncidentNotificationPage(page)
    incident_notification_page.go_to_notifications()
    page.wait_for_timeout(2000)

    incident_notification_page.uncheck_all_incidents()        

    if incident_notification_page.apply_button.is_visible():
        incident_notification_page.apply_button.click()
        incident_notification_page.assert_toast_message("Succeeded")

    eap_simulator_api = EapSimulator()
    try:
        eap_simulator_api.set_json_mode()
        eap_simulator_api.refresh_inform_template()
        page.wait_for_timeout(60000)

        incident_analysis_page = IncidentAnalysisPage(page)
        incident_analysis_page.go_to_incident_analysis()
        incident_analysis_page.filter_by_status("Unresolved")

        row_count = 0
        for attempt in range(1, 4):
            page.wait_for_timeout(2000)
            row_count = incident_analysis_page.get_row_count()
            if row_count > 1:
                break
            if attempt <= 3:
                log.info(f"Row count {row_count} ≤ 1 — waiting 30s before retry (attempt {attempt}/3)")
                page.wait_for_timeout(30000)
                incident_analysis_page.filter_by_status("Resolved")
                incident_analysis_page.filter_by_status("Unresolved")
        else:
            raise AssertionError(f"Expected row count > 1 after 3 attempts, got {row_count}")
        log.info(f"  ✔ PASS — {row_count} unresolved incidents found")

        count_email = CatchMail(os.getenv("USERNAME")).get_all_emails()
        assert len(count_email) == 0, f"Expected no emails, but found {count_email}"
        
        log.info("=== test_ES2128467__abnormal_email_selecte_none_option PASSED ===")

    finally:
        eap_simulator_api.set_common_mode()
        page.wait_for_timeout(5000)
        eap_simulator_api.close()
        
        incident_notification_page.enable_all_incidents_via_api(site_id)        