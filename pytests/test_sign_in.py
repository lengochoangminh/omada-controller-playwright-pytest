
import sys
from pathlib import Path

from pytest_playwright.pytest_playwright import context

parent_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(parent_dir))


from playwright.sync_api import Page, expect, sync_playwright, Browser
from models.login import LoginPage
from models.left_navigation_menu import LeftNavigationMenuPage
from models.incidents import IncidentsPage

def test__sign_up_bvt(browser: Browser):
    
    context = browser.new_context(ignore_https_errors=True)
    page = context.new_page()        
    
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in("minh.le@tp-link.com", "Aa112233!")        
    
    left_navigation_menu_page = LeftNavigationMenuPage(page)    
    left_navigation_menu_page.switch_site_view()    
    left_navigation_menu_page.go_to_incidents()
    
    incidents_page = IncidentsPage(page)
    incidents_page.go_to_settings()
    
    # page.pause()
    # page.wait_for_timeout(5000)        
    
    

