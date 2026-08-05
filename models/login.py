from playwright.sync_api import Page, expect, sync_playwright, Browser
import re

class LoginPage:
    
    def __init__(self, page):
        self.page = page
        self.user_name_input = page.get_by_placeholder('Username / TP-Link ID')
        self.password_input = page.get_by_role("textbox", name="Password")
        self.sign_in_button = page.get_by_role("link", name="Log in")

    def navigate(self):
        self.page.goto('https://127.0.0.1:8043')

    def sign_in(self, username, password):
        self.user_name_input.fill(username)        
        self.password_input.fill(password)        
        self.sign_in_button.click()
                                
        expect(self.page, "❌ Failed to sign in").to_have_url(re.compile("dashboardGlobal"))