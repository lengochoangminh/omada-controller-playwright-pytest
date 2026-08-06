# Omada Controller Web Automation

A **Playwright + pytest** end-to-end test automation framework for the **TP-Link Omada Controller** web interface, built on the Page Object Model (POM) pattern.

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Automation Framework | Playwright (Python sync API) |
| Test Framework | pytest + pytest-playwright |
| Pattern | Page Object Model (POM) |
| Logging | Python `logging` — console + timestamped file |
| Config | python-dotenv |
| Reporting | Allure, pytest-html |
| Python Version | 3.8+ |

---

## Project Structure

```
conftest.py              # Session fixtures: loads .env, inits logger, creates auth state
pytest.ini               # testpaths=pytests, markers defined here
pages/                   # Page Object classes (one file per feature area)
  login_page.py          # Session-aware: skips login when auth is already valid
  left_nav_page.py       # Session-aware: skips site switch when already selected
  incidents_page.py
pytests/
  __init__.py            # Barrel import — all test files use: from pytests.__init__ import *
  settings/              # Test files grouped by feature
    test_<ID>__<name>.py
test_data/               # CSV snapshot files for data-driven tests
  incidents.csv
utils/
  logger.py              # Singleton logger: console + timestamped file in logs/
scripts/
  extract_incidents.py   # Snapshot all incidents from the live page to CSV
logs/                    # Auto-created at runtime, gitignored
.auth/                   # Auth state file, auto-created at runtime, gitignored
```

---

## Setup

```powershell
# Create and activate virtual environment
python -m venv venv
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Environment File

Copy the example and fill in your values:

```powershell
copy .env.example .env\.env.beta_use1
```

Required variables:

```
BASE_URL=https://<controller-ip>:<port>
USERNAME=<admin-username>
PASSWORD=<admin-password>
SITE_NAME=<site-name>
```

## Session Management

To avoid repeating the sign-in flow on every test, the framework caches the browser auth state once per run:

1. `auth_state` fixture (session-scoped) logs in headlessly before any test, saves cookies + localStorage to `.auth/state.json`, then closes
2. Every test context loads that file via `storage_state` in `browser_context_args`
3. `LoginPage.sign_in()` waits up to 5 s for the login form — if it never appears (app redirected to dashboard), it skips sign-in
4. `LeftNavPage.switch_site_view()` checks if the target site is already selected and skips the dropdown if so

The auth file is deleted and recreated at the start of every session, so credentials are never stale. `.auth/` is gitignored.

---


```powershell
# Run a single test file
pytest -sv --headed pytests\settings\test_ES2128454__abnormal_setting_basic_check.py

# Run all tests
pytest -sv --headed

# Run by marker
pytest -sv --headed -m BVT
```

---

## Test File Conventions

- **Location**: `pytests/<feature>/test_<TestLinkID>__<description>.py`
- **One test function per file**, named `test_<ID>__<description>(page: Page)`
- Always start with `from pytests.__init__ import *`
- Always decorate with `@pytest.mark.testlink_id("<ID>")`
- Log `START` and `PASSED` boundaries around the test body

```python
from pytests.__init__ import *

@pytest.mark.testlink_id("ES9999999")
@pytest.mark.BVT
def test_ES9999999__example_check(page: Page):
    """
    Summary:
        <what this test verifies>
    """
    log = get_logger()
    log.info("=== test_ES9999999__example_check START ===")

    login_page = LoginPage(page)
    login_page.navigate()
    login_page.sign_in()

    left_nav_page = LeftNavPage(page)
    left_nav_page.switch_site_view()
    left_nav_page.go_to_incidents()

    # ... actions and assertions ...

    log.info("=== test_ES9999999__example_check PASSED ===")
```

---

## Pytest Markers

Defined in `pytest.ini`:

| Marker | Purpose |
|--------|---------|
| `Smoke` | Smoke tests |
| `BVT` | Build verification tests |
| `General` | General regression tests |
| `testlink_id` | Links test to TestLink (always required) |

---

## Data-Driven Tests

CSV files in `test_data/` drive assertions. To refresh the snapshot from the live controller:

```powershell
python scripts\extract_incidents.py
```

CSV format (`test_data/incidents.csv`):

```
category,incident_name,incident_definition,incident_object,incident_level
Access,DHCP address pool exhausted,The DHCP address pool is exhausted.,Switch,Critical
```

Fields containing commas must be quoted: `"Within 10 min, an unauthorized user..."`

---

## Logging

Every test run writes to both the terminal and a timestamped log file:

```
logs/test_YYYY-MM-DD_HH-MM-SS.log
```

Sample output:
```
[10:23:01] [INFO] === test_ES2128454__abnormal_setting_basic_check START ===
[10:23:02] [INFO] Navigating to https://...
[10:23:05] [INFO] Signing in as admin
[10:23:07] [INFO] Sign in successful
[10:23:15] [INFO] Asserting 52 incidents from CSV
[10:23:15] [INFO] Asserting incident row: [Access] DHCP address pool exhausted
[10:23:15] [INFO]   ✔ PASS
[10:23:30] [INFO] === test_ES2128454__abnormal_setting_basic_check PASSED (52 incidents verified) ===
```

---

## Generating New Test Scripts

Use the `/generate-test` prompt in GitHub Copilot Chat to scaffold a new test file from a test case description. It will produce the test file, update the barrel import, scaffold any new page class, and create a CSV if the test is data-driven.

- **Page Object Model**: Maintainable, scalable test architecture
- **Multi-Environment Support**: Testing across multiple environments (beta, staging, etc.)
- **Parallel Execution**: Run tests concurrently (4+ parallel workers)
- **Email Integration**: Automated email verification via mail.td service
- **Session Management**: Persistent session state for faster test execution
  - **Visual Testing**: OpenCV-based image comparison (SSIM scoring) for UI regression detection
- **Comprehensive Reporting**: HTML reports, Allure reports, and Playwright traces

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Automation Framework** | Playwright (Python) |
| **Test Framework** | pytest with pytest-playwright |
| **Parallel Execution** | pytest-xdist |
| **API Testing** | requests library |
| **BDD & Reporting** | Allure, pytest-html |
| **Data Generation** | Faker, pyotp (TOTP generation) |
| **Email Testing** | mail.td API integration |
| **Visual Testing** | OpenCV (cv2) + scikit-image (SSIM) |
| **Logging & Config** | python-dotenv, custom utilities |
| **Python Version** | 3.8+ |

---

## 🏗️ Architecture

### Design Pattern: Layered Page Object Model (POM) + API Client

- **Test layer (pytests/tests/<feature>/, pytests/api_tests/)** orchestrates flows using one function-based test per file, calling Page Objects and Unified_ID_API for setup and verification. UI tests are organised into feature subfolders: `company`, `general`, `login`, `mfa`, `profile`, `security`, `signup`, `_scripts`.
- **UI layer (pages)** encapsulates all Playwright locators and UI interactions in BasePage and its subclasses; tests never use raw selectors.
- **API layer (api/unified_id_api.py)** provides HTTPX-based clients for account, security, and organization endpoints to create/verify data alongside UI.
- **Infrastructure layer (pytests/conftest.py, pytests/config.py, .env, .secret, utilities)** centralizes fixtures, environment loading, logging, email/TOTP helpers, and storage_state management.
- **SAT layer (pysat)** mirrors UI tests and invokes pytest as an external runner for system-level regression suites.

```
┌─────────────────────────────────────────────────────────┐
│                    Test Cases (pytest)                   │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌──────────────────┐         ┌──────────────────────┐  │
│  │   Page Objects   │         │   API Client         │  │
│  │  (UI Actions &   │ ◄──────►│ (Backend Testing)    │  │
│  │   Assertions)    │         │                      │  │
│  └────────┬─────────┘         └──────────┬───────────┘  │
│           │                              │               │
│  ┌────────▼──────────────┐     ┌────────▼───────────┐   │
│  │ Playwright Browser    │     │ HTTP Requests      │   │
│  │ Automation            │     │ OAuth Token Mgmt   │   │
│  └──────────────────────┘     └────────────────────┘   │
│                                                           │
├─────────────────────────────────────────────────────────┤
│                  Utilities & Helpers                     │
│  • Email Helper      • Session Management               │
│  • Data Generators   • Screenshot/Trace Collection       │
│  • Logging           • Custom Assertions                │
└─────────────────────────────────────────────────────────┘
```

### Key Components

**Base UI Layer (pages/BasePage.py)**
- Foundation for all page objects with shared Playwright wrappers
- Common locator helpers (by text, placeholder, etc.), navigation, and assertions

**Authentication & Session Fixtures (pytests/conftest.py)**
- `fresh_session` launches a clean browser context and requires an explicit sign-in
- `session` reuses a stored session from .secret/storage_state.json, validates it by navigating to My Profile, and refreshes storage state when needed

**Environment & Configuration Management (pytests/config.py, .env/.env.*)**
- Pytest `--env` option selects the target environment (for example, beta_use1)
- `load_env` loads the matching .env file so helpers like UID_USER_NAME() read consistent URLs, credentials, and Graph/MSA settings

**API Client Layer (api/unified_id_api.py)**
- Unified_ID_API wraps HTTPX calls for account, security, and organization endpoints
- The `update_profile` helper demonstrates robust API testing patterns (custom headers, token override, and multiple HTTP methods) for /api/v1/account/updateInfo

**Email & 2FA Utilities (utilities/maildrop.py, utilities/catchmail.py, utilities/helpers.py)**
- MailDrop.cc (GraphQL) and CatchMail.io (REST, no auth) helpers fetch emails, extract reset/activation links, and MFA verification codes
- TOTP helpers (pyotp-based) generate time‑based codes from secrets retrieved via the API and stored in .secret/2fa_secret.json

**Reporting & Observability (conftest.py, logs/, trace/)**
- Optional email reporting via Microsoft Graph sends the HTML test report (and trace.zip when size permits) when `--send-email` is enabled
- Centralized logging, timestamped log files, and Playwright traces support fast debugging of failed runs

**Multi‑Tab Flows (pages/SignUpPage.py, PartnerProgramPage.py)**
- Patterns for opening activation or partner URLs in new tabs while keeping the main UID tab as the primary context
- Ensures tabs are closed cleanly, focus is restored to the main page, and SSO/session behavior is validated end‑to‑end

---

## 📋 Prerequisites

- **Python 3.8+** - [Install here](https://www.python.org/)
- **git** - Version control
- **virtualenv** - Virtual environment management
- **pip** - Python package manager (comes with Python)

---

## ⚙️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd UID_Web_Automation
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers
```bash
playwright install
```

### 5. Verify Installation
```bash
pytest --version
```

---

## 🔧 Configuration

### Environment Setup

1. **Copy Environment File**
   ```bash
   # Choose your environment (beta_use1, beta2_use1, or beta3_use1)
   copy .env\.env.beta_use1 .env
   ```

2. **Update Credentials**
   Edit `.env` and configure:
   ```env
   # Frontend & API URLs
   UID_URL=https://your-beta-uid-url.com
   API_BASE_URL=https://your-api-base-url.com

   # Test Accounts
   UID_USER_NAME=test@example.com
   UID_PWD=your_password

   # Multi-Account Testing
   MFA_EMAIL=2fa_enabled@example.com
   ORG_OWNER_EMAIL=owner@example.com
   ORG_MEMBER_EMAIL=member@example.com

   # Organization Setup
   COMPANY_ID=your-company-id
   NO_COUNTRY_ACCOUNT=account@example.com
   OTHER_REGION_ACCOUNT=regional@example.com
   ```

3. **Create Secrets Directory**
   ```bash
   mkdir .secret
   ```

### Environment Files
- `.env/.env.beta_use1` - Beta environment (primary)
- `.env/.env.beta2_use1` - Alternate beta environment
- `.env/.env.beta3_use1` - Third beta testing environment

Switch environments using the `--env` flag when running tests.

---

## 🚀 Running Tests

### Basic Test Execution

```bash
# Run all tests
pytest -sv --headed

# Run tests with specific environment
pytest -sv --headed --env=beta_use1

# Run specific test file
pytest ./pytests/tests/login/test_ES2020584__unified_id_login_bvt.py -sv --headed

# Run specific test case
pytest ./pytests/tests/login/test_ES2020584__unified_id_login_bvt.py::test_ES2020584__unified_id_login_bvt -sv
pytest ./pytests/api_tests/test_ES1455067__post_updateInfo_valid.py -sv

# Run tests for a specific feature folder
pytest ./pytests/tests/company/ -sv --headed
pytest ./pytests/tests/login/ -sv --headed

# Run only BVT (Build Verification Tests)
pytest -sv --headed -m BVT

```

### Advanced Options

```bash
# Parallel execution (4 workers)
pytest -sv -n 4

# With Allure reporting
pytest -sv --alluredir=allure-results

# With HTML report
pytest -sv --html=test-report.html --self-contained-html

# With trace recording
pytest -sv --trace-mode=on

# Send email to custom recipients (comma-separated)
pytest -sv --send-email --email-to="user1@abc.com,user2@abc.com" --html=test-report.html --self-contained-html

```

### Email Report

When `--send-email` is passed, an email with the HTML test report is automatically sent after test execution completes. The trace folder (`trace/`) is compressed and attached if tracing is enabled and the zip fits within the 3MB email limit.

| Option | Default | Description |
|--------|---------|-------------|
| `--send-email` | `off` | Enable sending test report email after execution |
| `--email-to` | `test@abc.com` | Comma-separated list of recipient email addresses |

Requires MS Graph credentials in the `.env` file:
```env
MS_GRAPH_CLIENT_ID=<Azure AD app client ID>
MS_GRAPH_TENANT_ID=<Azure AD tenant ID>
MS_GRAPH_CLIENT_SECRET=<Azure AD app client secret>
MS_GRAPH_FROM_EMAIL=<sender email address>
```

<img src=".\image_comparison\_ms_graph_email.jpg" width="25%">

### View Test Reports

```bash
# Generate and open Allure report
allure serve allure-results

# Open HTML report (after pytest completion)
# Open generated test-report.html in browser
```

---

## 📁 Project Structure

```
UID_Web_Automation/
│
├── pytests/
│   ├── tests/                          # 160+ UI test cases, organised by feature
│   │   ├── company/                    # Organisation management tests (~87 files)
│   │   ├── general/                    # Dark mode & general UI tests
│   │   ├── login/                      # Authentication & login tests
│   │   ├── mfa/                        # Two-factor authentication tests
│   │   ├── profile/                    # User profile tests
│   │   ├── security/                   # Security settings tests
│   │   ├── signup/                     # Registration & sign-up tests
│   │   ├── _scripts/                   # Standalone utility/bulk-action scripts
│   │   └── __init__.py                 # Shared wildcard imports for all UI tests
│   │
│   ├── api_tests/                      # API test files (13 files)
│   │   └── test_ES*.py
│   │
│   ├── conftest.py                     # Pytest fixtures & session mgmt
│   ├── config.py                       # Environment configuration loader
│   └── __init__.py
│
├── pages/                              # Page Object Model classes
│   ├── BasePage.py                     # Base class (common methods & locators)
│   ├── SignInPage.py                   # Login page
│   ├── SignUpPage.py                   # Registration page
│   ├── ProfilePage.py                  # User profile management
│   ├── SecurityPage.py                 # Security & account settings
│   ├── CompanyPage.py                  # Organization management
│   ├── ResetPasswordPage.py            # Password reset flows
│   ├── PartnerProgramPage.py           # Partner integration
│   └── __init__.py
│
├── api/                                # API Client Layer
│   ├── unified_id_api.py               # Main API client (OAuth, account, org endpoints)
│   └── __init__.py
│
├── utilities/                          # Helper Functions
│   ├── helpers.py                      # Data generators (UUID, TOTP, random data)
│   ├── email_helper.py                 # Email verification (mail.td integration)
│   ├── log_util.py                     # Custom logging configuration
│   ├── file_util.py                    # File operations
│   ├── maildrop.py                     # Email utilities
│   ├── visual_test.py                  # OpenCV-based image comparison (SSIM)
│   └── __init__.py
│
├── pysat/                              # SAT/Performance Tests
│   └── [Mirror of test files for performance testing]
│
├── .env/                               # Environment Configurations
│   ├── .env.beta_use1                  # Beta environment
│   ├── .env.beta2_use1                 # Alternative beta
│   └── .env.beta3_use1                 # Third beta instance
│
├── .secret/                            # Secrets (gitignored)
│   ├── storage_state.json              # Browser session state
│   └── 2fa_secret.json                 # TOTP secrets
│
├── image_comparison/                   # Expected & actual screenshots for visual tests
├── logs/                               # Test execution logs
├── trace/                              # Playwright trace files (debugging)
├── allure-results/                     # Allure test reports
├── assets/                             # Test assets & dummy data
│
├── requirements.txt                    # Python dependencies
├── pytest.ini                          # Pytest configuration
└── README.md                           # This file
```

### Directory Purposes

| Directory | Purpose |
|-----------|---------|
| `pytests/tests/<feature>/` | Test cases organised by feature subfolder (login, signup, profile, security, mfa, company, general, _scripts) |
| `pages/` | Page objects implementing Playwright locators & actions |
| `api/` | API client for backend testing & data setup |
| `utilities/` | Shared helpers (logging, data gen, email, file ops) |
| `.env/` | Environment-specific configurations (URLs, credentials) |
| `.secret/` | Session state & secrets (never commit) |
| `image_comparison/` | Expected baseline screenshots and marked diff images for visual tests |
| `logs/` | Test execution logs (timestamped) |
| `trace/` | Playwright traces for failed test debugging |
| `allure-results/` | Test report artifacts |

---

## ✍️ Writing Tests

### Test Structure

```python
# pytests/tests/test_example.py

import pytest
from pages.SignInPage import SignInPage
from pages.ProfilePage import ProfilePage
from api.unified_id_api import Unified_ID_API

@pytest.mark.BVT
@pytest.mark.SignIn_Login
class TestUserProfile:

    def test_ES2020999__user_can_update_profile(self, session):
        """Test that user can update profile information"""

        # session fixture provides authenticated browser context
        page = session

        # Instantiate page objects
        profile_page = ProfilePage(page)

        # Navigate and perform actions
        profile_page.navigate_to_profile()
        profile_page.click_edit_profile()
        profile_page.fill_first_name("John")
        profile_page.fill_last_name("Doe")
        profile_page.click_save()

        # Assert results
        profile_page.assert_toast_message_displayed("Profile updated successfully")
        assert profile_page.get_first_name() == "John"
```

### Using Page Objects

```python
class ProfilePage(BasePage):
    def __init__(self, page):
        super().__init__(page)

        # Define locators
        self.first_name_input = page.locator("input[name='firstName']")
        self.edit_btn = page.get_by_text("Edit Profile")
        self.save_btn = page.get_by_text("Save")

    def navigate_to_profile(self):
        self.navigate_to_my_profile()  # Inherited method

    def fill_first_name(self, name):
        self.click_by_locator(self.first_name_input)
        self.first_name_input.fill(name)

    def click_edit_profile(self):
        self.click_by_locator(self.edit_btn)

    def click_save(self):
        self.click_by_locator(self.save_btn)
        self.wait_for_element_hidden(self.save_btn)
```

### Using API Client

```python
# Setup test data via API
def test_user_can_delete_organization(session):
    # Create organization via API
    api = Unified_ID_API("test@example.com", "password")

    # Calls OAuth flow and authenticates
    org_response = api.create_organization("Test Org")
    org_id = org_response['id']

    # Use API data in UI tests
    page = session
    company_page = CompanyPage(page)
    company_page.navigate_to_company()
    company_page.delete_organization(org_id)

    # Verify via API
    organizations = api.get_organizations()
    org_ids = [org['id'] for org in organizations]

    assert org_id not in org_ids
```

### Available Fixtures

```python
@pytest.fixture
def session(page):
    """Authenticated browser session - auto-login, session state saved"""
    # Use this for tests requiring authentication

@pytest.fixture
def fresh_session(context):
    """New browser context - no active session"""
    # Use this for login/signup tests

@pytest.fixture
def page():
    """Single browser page (Playwright fixture)"""
    # Base empty page
```

---

## 📚 Test Authoring References

For day-to-day test creation and Copilot-assisted generation, use:

- [docs/README.md](docs/README.md)
- [docs/project-structure-test-organization.md](docs/project-structure-test-organization.md)
- [docs/new-test-playbook.md](docs/new-test-playbook.md)
- [docs/playwright-cli-integration.md](docs/playwright-cli-integration.md)
- [docs/copilot-test-autogen.md](docs/copilot-test-autogen.md)

Copilot quick instruction entrypoint:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)

---

## 🐛 Debugging & Reporting

### Viewing Test Failures

```bash
# Enable trace recording
pytest -sv --trace-mode=on

# Traces saved to: trace/
# View trace in Playwright Inspector:
playwright show-trace trace/trace.zip
```

### Checking Logs
```bash
# Logs saved to: logs/
# View latest execution log:
cat logs/test_execution.log
```

### Debug Print Statements
```python
# Playwright devtools
page.pause()  # Pauses execution, opens inspector

# Custom logging
from utilities.log_util import get_logger
logger = get_logger(__name__)
logger.info("Debug message")  # Logged to logs/ directory
```

---

## 🤝 Contributing

### Before Submitting Tests

1. **Follow Page Object Pattern**
   - Create page classes for each page
   - Keep locators & actions in page objects
   - Keep business logic in page methods

2. **Use Descriptive Names**
   - Test format: `test_ES[TICKET_ID]__[description]`
   - Method names: `action_object_state` (e.g., `fill_email_with_valid_address`)

3. **Add Test Markers**
   ```python
   @pytest.mark.BVT           # Core functionality
   @pytest.mark.SignIn_Login  # Feature category
   ```

4. **Document Complex Tests**
   ```python
   def test_ES2020999__complex_flow(session):
       """
       Test multi-step flow:
       1. Sign in with 2FA enabled account
       2. Enter TOTP code
       3. Verify session persists
       """
   ```

5. **Run Tests Before Submit**
   ```bash
   # Full test suite
   pytest -sv --html=test-report.html

   # Affected tests
   pytest -sv -k "your_test_name"
   ```