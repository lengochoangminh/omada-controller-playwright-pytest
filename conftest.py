import os
import pytest
from dotenv import load_dotenv
from pathlib import Path
from utils.logger import get_logger

ENV_FILE = Path(__file__).parent / ".env" / ".env.beta_use1"
load_dotenv(dotenv_path=ENV_FILE, override=True)

AUTH_FILE = Path(__file__).parent / ".auth" / "state.json"


@pytest.fixture(scope="session", autouse=True)
def init_logger():
    get_logger()


@pytest.fixture(scope="session")
def auth_state(playwright):
    """Log in once per session and persist the browser storage state."""
    log = get_logger()
    AUTH_FILE.parent.mkdir(exist_ok=True)
    log.info("Creating auth session...")
    if AUTH_FILE.exists():
        AUTH_FILE.unlink()
        log.info("Deleted existing auth state")    
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(ignore_https_errors=True)
    page = context.new_page()
    from pages.login_page import LoginPage
    login = LoginPage(page)
    login.navigate()
    login.sign_in()
    context.storage_state(path=str(AUTH_FILE))
    browser.close()
    log.info(f"Auth state saved to {AUTH_FILE}")
    return AUTH_FILE


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, auth_state):
    return {**browser_context_args, "ignore_https_errors": True, "storage_state": str(auth_state)}
