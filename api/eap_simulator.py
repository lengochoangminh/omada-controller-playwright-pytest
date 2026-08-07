import os, httpx

from utils.logger import get_logger


class EapSimulator:
    """HTTP client for the EAP device simulator."""

    def __init__(self):
        self.log = get_logger()
        self.base_url = os.getenv("EAP_SIMULATOR_URL", "http://localhost:10090")
        self.client = httpx.Client(timeout=30.0)

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    # -------------------------------------------------------------------------
    # Device
    # -------------------------------------------------------------------------

    def set_json_mode(self) -> None:
        url = f"{self.base_url}/device/setJsonMode"
        response = self.client.get(url)
        response.raise_for_status()
        self.log.info("set_json_mode: OK")

    def refresh_inform_template(self) -> None:
        url = f"{self.base_url}/device/refreshInformTemplate"
        response = self.client.get(url)
        response.raise_for_status()
        self.log.info("refresh_inform_template: OK")

    def set_common_mode(self) -> None:
        url = f"{self.base_url}/device/setCommonMode"
        response = self.client.get(url)
        response.raise_for_status()
        self.log.info("set_common_mode: OK")
