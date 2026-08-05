import pytest
from dotenv import load_dotenv
from pathlib import Path
from utils.logger import get_logger

ENV_FILE = Path(__file__).parent / ".env" / ".env.beta_use1"
load_dotenv(dotenv_path=ENV_FILE, override=True)


@pytest.fixture(scope="session", autouse=True)
def init_logger():
    get_logger()


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "ignore_https_errors": True}
