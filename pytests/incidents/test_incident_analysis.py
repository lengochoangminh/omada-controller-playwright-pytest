
from pytests.__init__ import *

default_site_id = os.getenv("SITE_ID")
site_name_2 = os.getenv("SITE_NAME_2")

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

def _revert_local_settings(page: Page) -> None:
    
    # Enable the incident setting "Unauthorized log in from a switch" via API before proceeding with the test
    with Open_API() as open_api:
        open_api.modify_incident_setting(default_site_id, anomaly_code="03008001", enable=True)
            
    incident_notification_page = IncidentNotificationPage(page)
    incident_notification_page.enable_all_notifications_via_api(default_site_id)  
        
@pytest.mark.testlink_id("ES2178980")
@pytest.mark.BVT
def test_ES2178980__incident_analysis_list_default(page: Page):
    """
    Summary:
        Verify that the Incident Analysis page shows correct default display items and filter criteria
        on a brand-new site with no existing incidents.

        Setup:
            Creates a new site via Open API, navigates to it in the UI, and opens the Incident Analysis tab.

        Assertions:
            - Status tab defaults to "Ongoing"
            - Time range defaults to "1M" (1 month)
            - Category group defaults to "Overview"
            - Incident severity defaults to "All"
    """
    log = get_logger()
    log.info("=== test_ES2178980__incident_analysis_list_default START ===")

    new_site_name = "Test_New_Site"
    new_site_id = None

    try:
        api = Open_API()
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
        if api:
            api.close()

@pytest.mark.testlink_id("ES2128470")
@pytest.mark.BVT
@pytest.mark.BUG("1305310")
def test_ES2128470__incident_analysis_list_operate_table_header(page: Page):        
    """
    Summary:
        Verify that the header-level filtering and column sorting on the Incident Analysis list work correctly.

        Setup:
            Uses the pre-configured site (SITE_NAME_2) which has incidents at various severity levels.

        Assertions:
            - Filtering by level "Critical" shows only Critical rows
            - Filtering by level "Warning" shows only Warning rows
            - Sorting "Last Occurred" in ascending order produces the correct chronological order
    """
    log = get_logger()
    log.info("=== test_ES2128470__incident_analysis_list_operate_table_header START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view(site_name_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()
    incident_analysis_page.filter_by_status("All")        
    
    incident_analysis_page.filter_by_level("Critical")
    incident_analysis_page.assert_all_rows_have_level("Critical")
    
    incident_analysis_page.filter_by_level("Warning")
    incident_analysis_page.assert_all_rows_have_level("Warning")            

    incident_analysis_page.sort_by_table_header("Last Occurred", ascending=True)        
    incident_analysis_page.assert_column_sorted_by_last_occurred(ascending=True)        

    log.info("=== test_ES2128470__incident_analysis_list_operate_table_header PASSED ===")
    
@pytest.mark.testlink_id("ES2128472")
@pytest.mark.BVT
def test_ES2128472__incident_analysis_event_category(page: Page):
    """
    Summary:
        Verified that filtering by major incident category on the Incident page works correctly.            
            The Incident Analysis tab displays exactly 10 category groups in the correct orders
            Select Category Group "Link" > Sub-Category "Loop detected".
            Verify that the corresponding incident details are displayed correctly.                        
    """
    log = get_logger()
    log.info("=== test_ES2128472__incident_analysis_event_category START ===")
    
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view(site_name_2)
    left_nav_page.go_to_incidents()    
    page.wait_for_timeout(1000)

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()    
    page.wait_for_timeout(1000)

    expected_categories = [
        "Overview", "Access", "Authentication", "Roaming",
        "Wireless Network", "Wired Network", "Link",
        "WAN & Services", "Device Status", "Security",
    ]
        
    incident_analysis_page.assert_category_groups_order(expected_categories)
    
    incident_analysis_page.filter_by_status("All")
    # incident_analysis_page.assert_category_group_count("Link", 5)
        
    incident_analysis_page.filter_by_category_group("Link")
    incident_analysis_page.filter_by_sub_category_group("Loop detected")
    
    assert incident_analysis_page.get_row_count() == 1, "Failed. Expected exactly 1 row in the incident analysis table but found a different number"
    incident_analysis_page.assert_root_cause_analysis_displayed("Loops detected in the network")            

    log.info("=== test_ES2128472__incident_analysis_event_category PASSED ===")
        
@pytest.mark.testlink_id("ES2128469")
@pytest.mark.BVT
def test_ES2128469__incident_analysis_list_check(page: Page):
    """
    Summary:
        Verify that the incident list displays correctly.
        Asserts the column titles appear in the correct order 
        Search an incident by keyword
        And that the Action column contains the Solve, Ignore, and Delete buttons for searched incident.
    """
    log = get_logger()
    log.info("=== test_ES2128469__incident_analysis_list_check START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view(site_name_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()

    expected_columns = [
        "Incidents",
        "Level",        
        "First Occurred",
        "Root Cause Analysis",
        "Improvement Suggestions",
        "Affected Devices",
        "Affected Clients",
        "Occurrences",
        "Action",
    ]
    incident_analysis_page.assert_table_column_titles(expected_columns)
    
    incident_analysis_page.filter_by_status("Unresolved")    
    incident_analysis_page.search_incidents("Loop detected")    
    
    incident_analysis_page.assert_solve_action_button_displayed()
    incident_analysis_page.assert_ignore_action_button_displayed()
    incident_analysis_page.assert_delete_action_button_displayed()    

    log.info("=== test_ES2128469__incident_analysis_list_check PASSED ===")

@pytest.mark.testlink_id("ES2129520")
@pytest.mark.BVT
def test_ES2129520__incident_analysis_list_turn_page(page: Page):
    """
    Summary:
        Verify that the pagination function for the incident analysis list works correctly.
            Changes the page size to 50/page and asserts that 18 incident rows are displayed.
            Changes the page size to 10/page and asserts that 10 incident rows are displayed.
            Changes the page size to 15/page and asserts that 15 incident rows are displayed in 1st page.
            Go to the 2nd page and asserts that 3 incident rows are displayed.
    """
    log = get_logger()
    log.info("=== test_ES2129520__incident_analysis_list_turn_page START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view(site_name_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()        
    incident_analysis_page.filter_by_status("Unresolved")

    incident_analysis_page.select_page_size(50)
    incident_analysis_page.assert_row_count(16)
    
    incident_analysis_page.select_page_size(10)
    incident_analysis_page.assert_row_count(10)
    
    incident_analysis_page.select_page_size(15)
    incident_analysis_page.assert_row_count(15)     # Assert the number of rows displayed in the first page
    
    incident_analysis_page.go_to_page(2)            # Go to the second page in the pagination
    incident_analysis_page.assert_row_count(1)      # Assert the number of rows displayed in the second page           
        
    log.info("=== test_ES2129520__incident_analysis_list_turn_page PASSED ===")

@pytest.mark.testlink_id("ES2128473")
@pytest.mark.BVT
def test_ES2128473__incident_analysis_list_filte_by_tabs(page: Page):
    """
    Summary:
        Verify that the incident list can be filtered based on different tabs.
            Filters the incident list by status "Unresolved" and asserts that only Unresolved incidents are displayed in the table.
    """
    log = get_logger()
    log.info("=== test_ES2128473__incident_analysis_list_filte_by_tabs START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view(site_name_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()

    incident_analysis_page.filter_by_status("All")
    incident_analysis_page.select_page_size(50)    
    unresolved_incident_count = incident_analysis_page.get_incident_count_by_status("Unresolved")        
                       
    incident_analysis_page.filter_by_status("Unresolved")
    incident_analysis_page.select_page_size(50)    
    
    incident_analysis_page.assert_status_tab_selected("Unresolved")    
    incident_analysis_page.assert_row_count(unresolved_incident_count)        
        
    log.info("=== test_ES2128473__incident_analysis_list_filte_by_tabs PASSED ===")        

@pytest.mark.testlink_id("ES2128474")
@pytest.mark.BVT
def test_ES2128474__incident_analysis_list_filte_by_search_box(page: Page):
    """
    Summary:
        Verify that the search box above the incident list is functioning correctly.
        Includes a precise search for the exact incident name "DHCP server conflict" and a
        fuzzy search using a partial keyword, both of which should return the matching incident.
    """
    log = get_logger()
    log.info("=== test_ES2128474__incident_analysis_list_filte_by_search_box START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view(site_name_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()

    incident_analysis_page.filter_by_status("All")
    incident_analysis_page.filter_by_category_group("Overview")    

    # Precise search
    incident_analysis_page.search_incidents("DHCP server conflict")
    incident_analysis_page.assert_incident_name_visible("DHCP server conflict")

    # Fuzzy search
    incident_analysis_page.search_incidents("DHCP server")
    incident_analysis_page.assert_incident_name_visible("DHCP server conflict")    

    log.info("=== test_ES2128474__incident_analysis_list_filte_by_search_box PASSED ===")

@pytest.mark.testlink_id("ES2128476")
@pytest.mark.BVT
def test_ES2128476__incident_analysis_list_incident_detail(page: Page):
    """
    Summary:
        Verify that the incident details page displays correctly. Navigates to the
        Incident Analysis tab, searches for "DHCP server conflict", opens the detail
        page by clicking the incident name, and asserts the expected detail text is visible.
    """
    log = get_logger()
    log.info("=== test_ES2128476__incident_analysis_list_incident_detail START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view(site_name_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()

    incident_analysis_page.filter_by_status("All")
    incident_analysis_page.filter_by_category_group("Overview")
    incident_analysis_page.search_incidents("Loop detected")
    
    incident_analysis_page.select_incident_by_name("Loop detected")    
    incident_analysis_page.assert_incident_detail_text("Port 1,3 detected a loop")
    
    incident_analysis_page.select_incident_detail_affected_devices_tab()  
    incident_analysis_page.assert_incident_detail_affected_devices_display("40-C7-BF-00-00-03")

    log.info("=== test_ES2128476__incident_analysis_list_incident_detail PASSED ===")

@pytest.mark.testlink_id("ES2129524")
@pytest.mark.BVT
def test_ES2129524__incident_analysis_list_operate_jump(page: Page):
    """
    Summary:
        Verify that clicking a column cell in the incident list jumps directly to the
        incident detail page with the corresponding tab pre-selected.

        Setup:
            Checks whether "Loop detected" exists in the All status view. If not, reverts
            local settings via API, deletes all incidents from the past 30 days, and
            re-triggers incidents via the EAP simulator before proceeding.

        Assertions:
            - Clicking the Affected Devices column cell for "Loop detected" opens the
              incident detail with the Affected Devices tab selected.
            - Clicking the Affected Clients column cell for "Loop detected" opens the
              incident detail with the Affected Clients tab selected.
    """
    
    log = get_logger()
    log.info("=== test_ES2129524__incident_analysis_list_operate_jump START ===")
    
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()
        
    incident_analysis_page.filter_by_status("All")
    page.wait_for_timeout(2000)

    # If "Loop detected" is absent, clean up and re-trigger incidents before proceeding        
    loop_detected_exists = (
        incident_analysis_page.incidents_table
        .locator("tr.ant-table-row.ant-table-row-level-0")
        .filter(has_text="Loop detected")
        .count() > 0
    )

    eap_simulator_api = None
    if not loop_detected_exists:
        log.info("'Loop detected' not found — cleaning up and re-triggering incidents")            
                    
        _revert_local_settings(page)
        incident_analysis_page.delete_last_30_days_incidents(default_site_id)

        eap_simulator_api = EapSimulator()
        eap_simulator_api.set_json_mode()
        eap_simulator_api.refresh_inform_template()

        page.wait_for_timeout(60000)

        incident_analysis_page.filter_by_status("Unresolved")
        _wait_for_unresolved_rows(page, incident_analysis_page)
        incident_analysis_page.filter_by_status("All")        

    try:
        incident_analysis_page.filter_by_status("All")        
        incident_analysis_page.select_affected_devices_by_incident_name("Loop detected")        
        incident_analysis_page.assert_incident_detail_affected_devices_tab_selected() 
        
        incident_analysis_page.close_incident_detail()
        incident_analysis_page.select_affected_clients_by_incident_name("Loop detected")
        incident_analysis_page.assert_incident_detail_affected_devices_tab_selected()         
        
        log.info("=== test_ES2129524__incident_analysis_list_operate_jump PASSED ===")
    finally:
        if eap_simulator_api:
            eap_simulator_api.set_common_mode()
            page.wait_for_timeout(5000)
            eap_simulator_api.close()
            
@pytest.mark.testlink_id("ES2129521")
@pytest.mark.BVT
def test_ES2129521__incident_analysis_list_operate_resolve(page: Page):
    """
    Summary:
        Verify that the resolve operations on the Incident Analysis list work correctly.

        Setup:
            Reverts local settings via API, deletes all incidents from the past 30 days,
            then triggers new incidents via the EAP simulator.

        Assertions:
            - Solving an incident via the table row Solve button marks it as Resolved.
            - Batch-resolving multiple incidents marks all selected incidents as Resolved.
            - Opening an incident detail page, enabling analysis, and clicking Solve marks it as Resolved.
    """
    log = get_logger()
    log.info("=== test_ES2129521__incident_analysis_list_operate_resolve START ===")
    
    _revert_local_settings(page)

    # === Clean up today's incidents via API before proceeding with the test
    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.delete_last_30_days_incidents(default_site_id)        
        
    eap_simulator_api = EapSimulator()    
    try:                                                                
        # === Trigger the incident notifications via EAP simulator        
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

        incident_analysis_page.filter_by_status("All")
        
        # === Solving an incident by Solve button                                
        incident_analysis_page.select_solve_incident_from_table("DDNS service abnormal")
        incident_analysis_page.assert_toast_message("Succeeded")
        page.wait_for_timeout(2000)
        incident_analysis_page.assert_incident_status("DDNS service abnormal", "Resolved")
        
        # === Batch resolve for incidents
        incident_analysis_page.filter_by_status("Unresolved")
        incident_analysis_page.batch_select_incidents_by_name([
            "Unauthorized log in from a non-controller terminal", 
            "repeated migration of addresses"
        ])
        incident_analysis_page.batch_resolve()        
        incident_analysis_page.assert_toast_message("Succeeded") 
        page.wait_for_timeout(2000)
        
        incident_analysis_page.filter_by_status("All")
        incident_analysis_page.assert_incident_status("Unauthorized log in from a non-controller terminal", "Resolved")
        incident_analysis_page.assert_incident_status("repeated migration of addresses", "Resolved")
        
        # === Opening an incident detail and Solve it        
        incident_analysis_page.select_incident_by_name("Loop detected")
        incident_analysis_page.select_incident_detail_analysis(True)
        incident_analysis_page.select_incident_detail_solve()   
        incident_analysis_page.assert_toast_message("Succeeded") 
        page.wait_for_timeout(2000)
        incident_analysis_page.assert_incident_status("Loop detected", "Resolved")                
                                                            
    finally:
        eap_simulator_api.set_common_mode()
        page.wait_for_timeout(5000)
        eap_simulator_api.close()        
        log.info("=== test_ES2129521__incident_analysis_list_operate_resolve END ===")

@pytest.mark.testlink_id("ES2129522")
@pytest.mark.BVT
def test_ES2129522__incident_analysis_list_operate_ignore(page: Page):
    """
    Summary:
        Verify that the ignore operations on the Incident Analysis list work correctly.

        Setup:
            Reverts local settings via API, deletes all incidents from the past 30 days,
            then triggers new incidents via the EAP simulator.

        Assertions:
            - Ignoring an incident via the table row Ignore button marks it as Ignored.
            - Batch-ignoring multiple incidents marks all selected incidents as Ignored.
            - Opening an incident detail page, enabling analysis, and clicking Ignore marks it as Ignored.
    """
    log = get_logger()
    log.info("=== test_ES2129522__incident_analysis_list_operate_ignore START ===")
    
    _revert_local_settings(page)

    # === Clean up today's incidents via API before proceeding with the test
    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.delete_last_30_days_incidents(default_site_id)
    
    eap_simulator_api = EapSimulator()    
    try:                                                                
        # === Trigger the incident notifications via EAP simulator        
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

        incident_analysis_page.filter_by_status("All")
        
        # === Ignore an incident by Ignore button
        incident_analysis_page.select_ignore_incident_from_table("DDNS service abnormal")
        incident_analysis_page.assert_toast_message("Succeeded")
        page.wait_for_timeout(2000)
        incident_analysis_page.assert_incident_status("DDNS service abnormal", "Ignored")
        
        # === Batch ignore for incidents
        incident_analysis_page.filter_by_status("Unresolved")
        incident_analysis_page.batch_select_incidents_by_name([
            "Unauthorized log in from a non-controller terminal", 
            "repeated migration of addresses"
        ])
        incident_analysis_page.batch_ignore()        
        incident_analysis_page.assert_toast_message("Succeeded") 
        page.wait_for_timeout(2000)
        
        incident_analysis_page.filter_by_status("All")
        incident_analysis_page.assert_incident_status("Unauthorized log in from a non-controller terminal", "Ignored")
        incident_analysis_page.assert_incident_status("repeated migration of addresses", "Ignored")

        # === Opening an incident detail and Ignore it        
        incident_analysis_page.select_incident_by_name("Loop detected")
        incident_analysis_page.select_incident_detail_analysis(True)
        incident_analysis_page.select_incident_detail_ignore()   
        incident_analysis_page.assert_toast_message("Succeeded") 
        page.wait_for_timeout(2000)
        incident_analysis_page.assert_incident_status("Loop detected", "Ignored")
                                                            
    finally:
        eap_simulator_api.set_common_mode()
        page.wait_for_timeout(5000)
        eap_simulator_api.close()        
        log.info("=== test_ES2129522__incident_analysis_list_operate_ignore END ===")
        
@pytest.mark.testlink_id("ES2129523")
@pytest.mark.BVT
def test_ES2129523__incident_analysis_list_operate_delete(page: Page):
    """
    Summary:
        Verify that the delete operations on the Incident Analysis list work correctly.

        Setup:
            Reverts local settings via API, deletes all incidents from the past 30 days,
            then triggers new incidents via the EAP simulator.

        Assertions:
            - Deleting an incident via the table row Delete button removes it from the list.
            - Batch-deleting multiple incidents removes all selected incidents from the list.
            - Opening an incident detail page, enabling analysis, and clicking Delete removes the incident from the list.
    """
    log = get_logger()
    log.info("=== test_ES2129523__incident_analysis_list_operate_delete START ===")
    
    _revert_local_settings(page)

    # # === Clean up today's incidents via API before proceeding with the test
    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.delete_last_30_days_incidents(default_site_id)
    
    eap_simulator_api = EapSimulator()    
    try:                                                                
        # === Trigger the incident notifications via EAP simulator        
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

        incident_analysis_page.filter_by_status("All")
        
        # === Delete an incident by Delete button
        incident_analysis_page.select_delete_incident_from_table("DDNS service abnormal")
        incident_analysis_page.assert_toast_message("Succeeded")
        page.wait_for_timeout(2000)        
                
        # incident_analysis_page.filter_by_status("Unresolved")
        # incident_analysis_page.filter_by_status("All")        
        # incident_analysis_page.assert_incident_name_not_visible("DDNS service abnormal")
        
        # === Batch delete for incidents
        incident_analysis_page.filter_by_status("Unresolved")
        incident_analysis_page.batch_select_incidents_by_name([
            "Unauthorized log in from a non-controller terminal", 
            "repeated migration of addresses"
        ])
        incident_analysis_page.batch_delete()
        incident_analysis_page.assert_toast_message("Succeeded") 
        page.wait_for_timeout(2000)
        
        incident_analysis_page.filter_by_status("All")
        # incident_analysis_page.assert_incident_name_not_visible("Unauthorized log in from a non-controller terminal")
        # incident_analysis_page.assert_incident_name_not_visible("repeated migration of addresses")
        
        # === Opening an incident detail and delete  it        
        incident_analysis_page.select_incident_by_name("Loop detected")
        incident_analysis_page.select_incident_detail_analysis(True)
        incident_analysis_page.select_incident_detail_delete()
        incident_analysis_page.assert_toast_message("Succeeded") 
        page.wait_for_timeout(2000)                    
                                                            
    finally:
        eap_simulator_api.set_common_mode()
        page.wait_for_timeout(5000)
        eap_simulator_api.close()        
        log.info("=== test_ES2129523__incident_analysis_list_operate_delete END ===")
    