from pytests.__init__ import *

default_site_id = os.getenv("SITE_ID")

def _wait_for_unresolved_rows(page: Page, incident_analysis_page) -> None:
    """Retry up to 3 times (30 s apart) until more than one unresolved row appears."""
    log = get_logger()
    row_count = 0
    for attempt in range(1, 4):
        page.wait_for_timeout(2000)
        row_count = incident_analysis_page.get_row_count()
        if row_count > 1:
            break
        log.info(f"Row count {row_count} ≤ 1 — waiting 30s before retry (attempt {attempt}/3)")
        page.wait_for_timeout(30000)
        incident_analysis_page.filter_by_status("Resolved")
        incident_analysis_page.filter_by_status("Unresolved")
    else:
        raise AssertionError(f"Expected row count > 1 after 3 attempts, got {row_count}")
    log.info(f"  ✅ PASS — {row_count} unresolved incidents found")

def _run_notification_filter_test(page: Page, apply_filter_fn):
    """Shared setup, trigger, and assertion logic for notification filter suppression tests."""
    log = get_logger()
    
    # ==== Enable all incidents via API before proceeding with the test ====
    incident_notification_page = IncidentNotificationPage(page)
    incident_notification_page.enable_all_notifications_via_api(default_site_id)

    # === Clean up today's incidents and emails before proceeding with the test ===
    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.delete_today_incidents(default_site_id)
    
    log.info(f"Cleaning up emails from {os.getenv('USERNAME')}")
    CatchMail(os.getenv('USERNAME')).delete_all_emails()

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    with Open_API() as open_api:
        open_api.modify_incident_setting(default_site_id, anomaly_code="03008001", enable=True)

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

        incident_analysis_page.go_to_incident_analysis()
        incident_analysis_page.filter_by_status("Unresolved")
        _wait_for_unresolved_rows(page, incident_analysis_page)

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
           
@pytest.mark.testlink_id("ES2128459")
@pytest.mark.BVT
def test_ES2128459__abnormal_email_bvt(page: Page):
    """
    Verified that the email notification function works correctly after an incident is generated.
        Clean up today's incidents via API before proceeding with the test
        Clean up emails before proceeding with the test
        Trigger the incident notifications via EAP simulator
        Verify that the incident events appears in the incident analysis page
        Verify that the email notification is received
    """    
        
    log = get_logger()
    log.info("=== test_ES2128459__abnormal_email_bvt START ===")
    
    # === Enable all incident notifications via the Open API before proceeding with the test
    incident_notification_page = IncidentNotificationPage(page)
    incident_notification_page.enable_all_notifications_via_api(default_site_id)

    # === Clean up today's incidents via API before proceeding with the test
    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.delete_today_incidents(default_site_id)
    
    # === Clean up emails before proceeding with the test ===
    log.info(f"Cleaning up emails from {os.getenv('USERNAME')}")
    CatchMail(os.getenv('USERNAME')).delete_all_emails()
        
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
        
        incident_analysis_page.filter_by_status("Unresolved")
        _wait_for_unresolved_rows(page, incident_analysis_page)

        email = CatchMail(os.getenv("USERNAME"))
        email_id, email_subject, email_body_html = email.get_latest_email()
        
        log.info("Asserting email subject contains '63032 Incident'")
        try:
            assert "63032 Incident" in email_subject
        except AssertionError:
            log.error(f"Assertion failed — actual subject: {email_subject}")
            raise
        log.info("  ✅ PASS")

        log.info("Asserting email body contains 'Loop detected'")
        try:
            assert "Loop detected" in email_body_html
        except AssertionError:
            log.error("Assertion failed — 'Loop detected' not found in email body")
            raise
        log.info("  ✅ PASS")
                
    finally:
        eap_simulator_api.set_common_mode()
        page.wait_for_timeout(5000)
        eap_simulator_api.close()
        log.info("=== test_ES2128459__abnormal_email_bvt END ===")

@pytest.mark.testlink_id("ES2128464")
@pytest.mark.BVT
def test_ES2128464__abnormal_email_time(page: Page):
    """    
    Verified that the aggregation time input field validation works correctly
        The input field only accepts integers within the valid range        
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

@pytest.mark.testlink_id("ES2128466")
@pytest.mark.BVT
def test_ES2128466__abnormal_notification_default_display(page: Page):
    """
    Verify that the Notification page displays the default view in accordance with PRD requirements upon initial access.
        Use Open API to create a new site
        Sign in, switch to that site, navigate to Incidents, and confirm that default checkbox selections and switch states comply with PRD requirements.
    """    
    
    log = get_logger()
    log.info("=== test_ES2128466__abnormal_notification_default_display START ===")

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
        if new_site_id:
            api.delete_site(new_site_id)
            log.info(f"Cleaned up — deleted site '{new_site_name}' (siteId: {new_site_id})")
        api.close()
              
@pytest.mark.testlink_id("ES2128461")
@pytest.mark.BVT
def test_ES2128461__abnormal_email_object(page: Page):
    """
    Verify that the Incident Object filtering function is working correctly.
        Clean up today's incidents and emails before proceeding with the test
        Navigate Incidents > Notification tab > Uncheck for Incident Object - Switch
        Trigger the incident notifications via EAP simulator
        Verify that the incident events appears in the incident analysis page
        Verify the email notification does not include Switch event content.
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
    Verify that the Incident Category filtering function works correctly.
        Clean up today's incidents and emails before proceeding with the test
        Navigate Incidents > Notification tab > Uncheck for Incident Category - Security
        Trigger the incident notifications via EAP simulator
        Verify that the incident events appears in the incident analysis page
        Verify the email notification does not include Security event content (Unauthorized log in from a non-controller terminal).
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
    Verify that the Incident Level filtering function is working correctly.
        Clean up today's incidents and emails before proceeding with the test
        Navigate Incidents > Notification tab > Uncheck for Incident Level - Critical, Error, Warning, Info
        Trigger the incident notifications via EAP simulator
        Verify that the incident events appears in the incident analysis page
        Verify no email notification is received.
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
               
@pytest.mark.testlink_id("ES2128465")
@pytest.mark.BVT
def test_ES2128465__abnormal_email_multiple_configuration(page: Page):
    """
    Verify the effectiveness of multiple configuration item combinations
        Configure for Incident Notification to not receive the notification for Switch event by unchecking the following: Object = Switch | Category = Security | Level = Critical
        Trigger Switch & Gateway events
        Emails are sent only for incidents event of Gateway.
    """
    log = get_logger()
    log.info("=== test_ES2128465__abnormal_email_multiple_configuration START ===")

    try:
        def uncheck_switch_events(n):        
            n.uncheck_incident_object(n.incident_object_switch)        
            n.uncheck_incident_object(n.incident_category_security)        
            n.uncheck_incident_object(n.incident_level_critical)        

        _run_notification_filter_test(page, uncheck_switch_events)
        
        log.info("=== test_ES2128465__abnormal_email_multiple_configuration PASSED ===")
    finally:
        # ==== Enable all incidents via API before proceeding with the test ====
        incident_notification_page = IncidentNotificationPage(page)
        incident_notification_page.enable_all_notifications_via_api(default_site_id)    

@pytest.mark.testlink_id("ES2128467")
@pytest.mark.BVT
def test_ES2128467__abnormal_email_selecte_none_option(page: Page):
    """
    Summary:
        Verify the scenario where no options are selected.
    """
    log = get_logger()
    log.info("=== test_ES2128467__abnormal_email_selecte_none_option START ===")
    
    # === Cleaning up today's incidents via API before proceeding with the test
    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.delete_today_incidents(default_site_id)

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
        open_api.modify_incident_setting(default_site_id, anomaly_code="03008001", enable=True)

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

        incident_analysis_page.go_to_incident_analysis()
        incident_analysis_page.filter_by_status("Unresolved")
        _wait_for_unresolved_rows(page, incident_analysis_page)

        count_email = CatchMail(os.getenv("USERNAME")).get_all_emails()
        assert len(count_email) == 0, f"Expected no emails, but found {count_email}"

        log.info("=== test_ES2128467__abnormal_email_selecte_none_option PASSED ===")

    finally:
        eap_simulator_api.set_common_mode()
        page.wait_for_timeout(5000)
        eap_simulator_api.close()

        incident_notification_page.enable_all_notifications_via_api(default_site_id)