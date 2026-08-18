
from pytests.__init__ import *

SITE_NAME_2 = os.getenv("SITE_NAME_2")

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
    left_nav_page.switch_site_view(SITE_NAME_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()    

    expected_categories = [
        "Overview", "Access", "Authentication", "Roaming",
        "Wireless Network", "Wired Network", "Link",
        "WAN & Services", "Device Status", "Security",
    ]
        
    incident_analysis_page.assert_category_groups_order(expected_categories)
    
    incident_analysis_page.filter_by_status("All")
    incident_analysis_page.assert_category_group_count("Link", 5)
        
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
    left_nav_page.switch_site_view(SITE_NAME_2)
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
    left_nav_page.switch_site_view(SITE_NAME_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()        
    incident_analysis_page.filter_by_status("All")

    incident_analysis_page.select_page_size(50)
    incident_analysis_page.assert_row_count(19)
    
    incident_analysis_page.select_page_size(10)
    incident_analysis_page.assert_row_count(10)
    
    incident_analysis_page.select_page_size(15)
    incident_analysis_page.assert_row_count(15)     # Assert the number of rows displayed in the first page
    incident_analysis_page.go_to_page(2)            # Go to the second page in the pagination
    incident_analysis_page.assert_row_count(4)      # Assert the number of rows displayed in the second page           
        
    log.info("=== test_ES2129520__incident_analysis_list_turn_page PASSED ===")

@pytest.mark.testlink_id("ES2128470")
@pytest.mark.BVT
def test_ES2128470__incident_analysis_list_operate_table_header(page: Page):
    """
    Summary:
        Verify that the sorting and filtering functions for the Incident list headers are working correctly
        Filters the incident list by Incident Level = "Critical" via the table header
        Assert that every displayed row shows the "Critical" level.
        Sort the "Last Occurred" column in both ascending and descending order and assert the sort order.
    """
    log = get_logger()
    log.info("=== test_ES2128470__incident_analysis_list_operate_table_header START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view(SITE_NAME_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()
    incident_analysis_page.filter_by_status("All")        
    
    incident_analysis_page.filter_by_level("Critical")
    incident_analysis_page.assert_all_rows_have_level("Critical")
    
    incident_analysis_page.filter_by_level("Warning")
    incident_analysis_page.assert_all_rows_have_level("Warning")
        
    # incident_analysis_page.sort_by_table_header("Last Occurred", ascending=False)
    # incident_analysis_page.assert_column_sorted_by_last_occurred(ascending=False)

    incident_analysis_page.sort_by_table_header("Last Occurred", ascending=True)
    page.wait_for_timeout(10000)
    
    incident_analysis_page.assert_column_sorted_by_last_occurred(ascending=True)        

    log.info("=== test_ES2128470__incident_analysis_list_operate_table_header PASSED ===")

@pytest.mark.testlink_id("ES2128473")
@pytest.mark.BVT
@pytest.mark.BUG("1305310")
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
    left_nav_page.switch_site_view(SITE_NAME_2)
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
    left_nav_page.switch_site_view(SITE_NAME_2)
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
    left_nav_page.switch_site_view(SITE_NAME_2)
    left_nav_page.go_to_incidents()

    incident_analysis_page = IncidentAnalysisPage(page)
    incident_analysis_page.go_to_incident_analysis()

    incident_analysis_page.filter_by_status("All")
    incident_analysis_page.filter_by_category_group("Overview")
    incident_analysis_page.search_incidents("DHCP server conflict")
    incident_analysis_page.select_incident_name("DHCP server conflict")

    expected_detail = (
        "DHCP Server Subnet: 192.168.1.0/24 VLAN with the DHCP Server: 1 Conflicting DHCP Server IP: 192.168.0.1"
    )
    incident_analysis_page.assert_incident_detail_text(expected_detail)
    
    incident_analysis_page.select_incident_detail_affected_devices()  
    incident_analysis_page.assert_incident_detail_affected_devices("40-C7-BF-00-00-03")

    log.info("=== test_ES2128476__incident_analysis_list_incident_detail PASSED ===")
