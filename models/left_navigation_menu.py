from playwright.sync_api import Page, expect, sync_playwright, Browser
import re

class LeftNavigationMenuPage:
    
    def __init__(self, page):
        self.page = page
        
        self.dashboard_menu_link = page.get_by_text("Dashboard")
        self.site_item = page.locator("tbody").get_by_text("v63032")
        
        self.icon_name_SelectIconDown = page.locator(".ant-select-selection-search-input")
        self.target_site_option = page.get_by_role("option").get_by_text("v63032")
        
        # ==== Site View ====
        self.incidents_menu = page.get_by_text("Incidents").first
        
                
    def switch_site_view(self):
        self.icon_name_SelectIconDown.click()
        self.target_site_option.click()
        
    def go_to_incidents(self):
        self.incidents_menu.click()
        
        
        
        
        
        
            #     page.get_by_text("v63032").nth(2).click()
    # page.locator("div").filter(has_text=re.compile(r"^v63032$")).nth(5).click()
    # page.locator("div").filter(has_text=re.compile(r"^v63032$")).nth(4).click()
    # page.get_by_text("Global").click()
    # page.locator("div").filter(has_text=re.compile(r"^Global View$")).nth(1).click()
    # page.get_by_role("option").get_by_text("v63032").click()
    # page.get_by_text("Incidents").first.click()
    