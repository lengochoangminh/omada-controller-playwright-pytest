import pytest
from dotenv import load_dotenv
from pathlib import Path
from utils.logger import get_logger

ENV_FILE = Path(__file__).parent / ".env" / ".env.local_controller"
load_dotenv(dotenv_path=ENV_FILE, override=True)

AUTH_FILE = Path(__file__).parent / ".auth" / "state.json"
TRACE_DIR = Path(__file__).parent / "trace"

def pytest_addoption(parser):
    parser.addoption(
        "--trace-mode",
        action="store",
        default="off",
        help="Enable tracing: 'on' or 'off'",
    )
    parser.addoption(
        "--testlink-id",
        action="store",
        default=None,
        help="Run only the test with this TestLink ID",
    )
    parser.addoption(
        "--login_username",
        action="store",
        default=None,
        help="Override LOGIN_USERNAME from .env",
    )
    parser.addoption(
        "--login_password",
        action="store",
        default=None,
        help="Override LOGIN_PASSWORD from .env",
    )


def pytest_configure(config):
    import os
    username = config.getoption("--login_username", default=None)
    password = config.getoption("--login_password", default=None)
    if username:
        os.environ["LOGIN_USERNAME"] = username
    if password:
        os.environ["LOGIN_PASSWORD"] = password


def pytest_collection_modifyitems(config, items):
    tid = getattr(config.option, "testlink_id", None)
    if not tid:
        return
    selected = [
        i for i in items
        if any(m.args and m.args[0] == tid for m in i.iter_markers("testlink_id"))
    ]
    deselected = [i for i in items if i not in selected]
    config.hook.pytest_deselected(items=deselected)
    items[:] = selected
    
@pytest.fixture(scope="session", autouse=True)
def init_logger():
    get_logger()


# @pytest.fixture(scope="session")
# def auth_state(playwright):
#     """Log in once per session and persist the browser storage state."""
#     log = get_logger()
#     AUTH_FILE.parent.mkdir(exist_ok=True)
#     log.info("Creating auth session...")
#     AUTH_FILE.unlink(missing_ok=True)
#     log.info("Deleted existing auth state")
#     browser = playwright.chromium.launch(headless=True)
#     context = browser.new_context(ignore_https_errors=True)
#     page = context.new_page()    
#     login = LoginPage(page)
#     login.navigate()
#     login.sign_in()
#     context.storage_state(path=str(AUTH_FILE))
#     browser.close()
#     log.info(f"Auth state saved to {AUTH_FILE}")
#     return AUTH_FILE


# @pytest.fixture(scope="session")
# def browser_context_args(browser_context_args, auth_state):
#     return {**browser_context_args, "ignore_https_errors": True, "storage_state": str(auth_state)}

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "ignore_https_errors": True}

@pytest.fixture
def page(context, request):
    trace_on = request.config.getoption("--trace-mode", default="off").lower() == "on"
    if trace_on:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    page = context.new_page()
    # page.set_viewport_size({"width": 1920, "height": 1080})
    yield page
    page.close()

    if trace_on:
        TRACE_DIR.mkdir(exist_ok=True)
        context.tracing.stop(path=str(TRACE_DIR / f"{request.node.name}.zip"))
