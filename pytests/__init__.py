import csv, pytest, os
from pathlib import Path
from datetime import datetime, timezone
from playwright.sync_api import Page, expect

from utils.logger import get_logger
from utils.catchmail import CatchMail

from pages.login_page import LoginPage
from pages.left_nav_page import LeftNavPage
from pages.incidents_page import IncidentsPage

from api.open_api import Open_API
from api.eap_simulator import EapSimulator