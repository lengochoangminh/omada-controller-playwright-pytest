
class IncidentsPage:
    
    def __init__(self, page):
        self.page = page
        self.settings_tab = page.get_by_text("Settings", exact=True)
        
    def go_to_settings(self):
        self.settings_tab.click()

    