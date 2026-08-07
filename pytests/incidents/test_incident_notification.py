from pytests.__init__ import *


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
    
    try:            
        # === Clean up today's incidents via API before proceeding with the test
        now = datetime.now(timezone.utc)
        start_time = int(now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000)
        end_time = int(now.timestamp() * 1000)
        site_id = os.getenv("SITE_ID")

        with Open_API() as open_api:
            incidents = open_api.get_incidents(site_id, start_time, end_time)
            if incidents:
                log.info(f"Found {len(incidents)} incident type(s) — deleting...")
                open_api.delete_incidents(site_id, start_time, end_time, incidents)
            else:
                log.info("No incidents found for today — skipping delete")            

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
        
        incidents_page = IncidentsPage(page)
        incidents_page.filter_by_status("Unresolved")

        row_count = 0
        for attempt in range(1, 4):
            page.wait_for_timeout(2000)
            row_count = incidents_page.get_row_count()
            if row_count > 1:
                break
            if attempt <= 3:
                log.info(f"Row count {row_count} ≤ 1 — waiting 30s before retry (attempt {attempt}/3)")
                page.wait_for_timeout(30000)
                incidents_page.filter_by_status("Resolved")
                incidents_page.filter_by_status("Unresolved")                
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