# Omada Controller Web Automation

End-to-end UI test suite for the Omada Controller web interface, built with **Playwright (sync API)** + **pytest** using the **Page Object Model** pattern.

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
conftest.py              # Session fixtures: auth state, tracing, .env loading
pytest.ini               # Test paths, markers, rerun config
pages/                   # Page Object classes (one per feature area)
  base_page.py           # BasePage — inherited by all page classes
  login_page.py
  left_nav_page.py
  incident_analysis_page.py
  incident_setting_page.py
  incident_notification_page.py
pytests/                 # Test functions grouped by feature area
  __init__.py            # Barrel import — all tests use: from pytests.__init__ import *
  incidents/
    test_incident_settings.py
    test_incident_notification.py
    test_incident_analysis.py
pysat/                   # PYSAT CI wrappers — invoke pytests via subprocess
api/
  open_api.py            # Open_API client (Omada Controller OpenAPI v2)
  eap_simulator.py       # EapSimulator client for device simulation
utils/
  logger.py              # Singleton logger: console + timestamped log file
  catchmail.py           # CatchMail email verification helper
test_data/               # CSV files for data-driven tests
logs/                    # Auto-created at runtime (gitignored)
.auth/                   # Browser auth state (gitignored)
trace/                   # Playwright trace zips (when --trace-mode=on)
```

## Prerequisites

- Python 3.10+
- A running Omada Controller instance

## Setup

```powershell
# Clone and enter the project
git clone <repo-url>
cd Omada-Controller-Web-Auto

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Environment Configuration

Copy the example env file and fill in your values:

```powershell
mkdir .env
copy .env.example .env\.env.beta_use1
```

Required variables:

| Variable | Description |
|----------|-------------|
| `BASE_URL` | Controller URL, e.g. `https://192.168.1.1:8043` |
| `USERNAME` | Login username / TP-Link ID |
| `PASSWORD` | Login password |
| `SITE_NAME` | Target site name for tests |
| `SITE_ID` | Target site ID (used by API calls) |
| `OPEN_API_USERNAME` | OpenAPI v2 username |
| `OPEN_API_PASSWORD` | OpenAPI v2 password |
| `EAP_SIMULATOR_URL` | EAP simulator endpoint (default: `http://localhost:10090`) |

## Running Tests

```powershell
# Run a specific test file
pytest -sv --headed pytests\incidents\test_incident_settings.py

# Run a specific test by TestLink ID
pytest -sv --headed --testlink-id ES2128454

# Run all tests
pytest -sv --headed

# Run with tracing enabled
pytest -sv --headed --trace-mode=on pytests\incidents\test_incident_settings.py
```

## Pytest Markers

| Marker | Description |
|--------|-------------|
| `BVT` | Build verification tests |
| `Smoke` | Smoke tests |
| `General` | General tests |
| `testlink_id` | Links test to a TestLink case ID (always required) |

Tests automatically retry once on failure (`reruns = 1`).

## Auth & Session

The `conftest.py` session fixture logs in once per test session, saves browser state to `.auth/state.json`, and injects it into every test context. `sign_in()` and `switch_site_view()` are called in every test but skip automatically when the session is already valid.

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
[10:23:15] [INFO]   ✅ PASS
[10:23:30] [INFO] === test_ES2128454__abnormal_setting_basic_check PASSED (52 incidents verified) ===
```

---