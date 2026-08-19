import os, uuid, httpx

from utils.logger import get_logger


class Open_API:
    """HTTP client for the Omada Controller OpenAPI (v2)."""

    def __init__(self, username: str | None = None, password: str | None = None):
        self.log = get_logger()
        self.base_url = os.getenv("BASE_URL", "https://127.0.0.1:8043")
        self.username = username or os.getenv("OPEN_API_USERNAME")
        self.password = password or os.getenv("OPEN_API_PASSWORD")

        self.omadac_id: str | None = None
        self.token: str | None = None
        self.session_id: str | None = None

        # SSL verification disabled — controller uses a self-signed certificate
        self.client = httpx.Client(timeout=30.0, verify=False)

        self._login()

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    # -------------------------------------------------------------------------
    # Authentication
    # -------------------------------------------------------------------------

    def _login(self):
        """Authenticate and store omadacId, token, and TPOMADA_SESSIONID."""
        url = f"{self.base_url}/api/v2/login"
        payload = {
            "username": self.username,
            "password": self.password,
            "terminalUUID": str(uuid.uuid4()),
            "rmEnable": True,
        }
        headers = {"Content-Type": "application/json"}

        response = self.client.post(url, json=payload, headers=headers)
        response.raise_for_status()

        data = response.json()
        if data.get("errorCode") != 0:
            raise Exception(f"Login failed: {data.get('msg') or data.get('message')}")

        result = data.get("result", {})
        self.omadac_id = result.get("omadacId")
        self.token = result.get("token")

        if not self.omadac_id or not self.token:
            raise Exception("Login response missing omadacId or token")

        self.session_id = response.cookies.get("TPOMADA_SESSIONID")
        if not self.session_id:
            raise Exception("Login response missing TPOMADA_SESSIONID cookie")

        self.log.info(f"Logged in — omadacId: {self.omadac_id}")
        self.log.info(f"Token: {self.token}")
        self.log.info(f"TPOMADA_SESSIONID: {self.session_id}")

    def _auth_headers(self) -> dict:
        return {
            "csrf-token": self.token,
            "omada-request-source": "web-local",
        }

    # -------------------------------------------------------------------------
    # Anomaly / Incidents
    # -------------------------------------------------------------------------

    def get_incidents(
        self,
        site_id: str,
        start_time: int,
        end_time: int,
        page_size: int = 100,
    ) -> dict[str, list]:
        """
        Fetch all anomaly incidents for a site and return
        {anomalyCode: [object, ...]} for every incident across all pages.
        """
        url = f"{self.base_url}/openapi/v1/{self.omadac_id}/sites/{site_id}/anomaly/incidents"
        result: dict[str, list] = {}
        page = 1

        while True:
            params = {
                "page": page,
                "pageSize": page_size,
                "filters.startTime": start_time,
                "filters.endTime": end_time,
            }

            response = self.client.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()

            data = response.json()
            if data.get("errorCode") != 0:
                raise Exception(f"get_incidents failed: {data.get('msg') or data.get('message')}")

            page_result = data.get("result", {})
            incidents = page_result.get("data", [])

            for incident in incidents:
                anomaly_code = incident.get("anomalyCode")
                objects = incident.get("object", [])
                if anomaly_code is not None:
                    result.setdefault(anomaly_code, []).extend(objects)

            total_rows = page_result.get("totalRows", 0)
            self.log.info(f"get_incidents page {page}: fetched {len(incidents)} of {total_rows} total")

            if page * page_size >= total_rows:
                break
            page += 1

        return result

    def modify_incident_setting(self, site_id: str, anomaly_code: str, enable: bool) -> None:
        """Enable or disable a single incident event type for a site (PATCH)."""
        url = f"{self.base_url}/openapi/v1/{self.omadac_id}/sites/{site_id}/anomaly/setting/modify"
        payload = {"anomalyCode": anomaly_code, "enable": enable}

        response = self.client.patch(url, json=payload, headers=self._auth_headers())
        response.raise_for_status()

        if response.content:
            data = response.json()
            if data.get("errorCode") != 0:
                raise Exception(f"modify_incident_setting failed: {data.get('msg') or data.get('message')}")

        state = "enabled" if enable else "disabled"
        self.log.info(f"Incident {anomaly_code} {state} for site {site_id}")

    def delete_incidents(
        self,
        site_id: str,
        start_time: int,
        end_time: int,
        incidents: dict[str, list],
        status: int = 0,
    ) -> None:
        """Delete incidents using the dict returned by get_incidents()."""
        url = f"{self.base_url}/openapi/v1/{self.omadac_id}/sites/{site_id}/anomaly/incidents"
        headers = {
            **self._auth_headers(),
            "content-type": "application/json;charset=UTF-8",
        }
        payload = {
            "startTime": start_time,
            "endTime": end_time,
            "status": status,
            "selectAll": "false",
            "incidents": [
                {"anomalyCode": code, "object": objects}
                for code, objects in incidents.items()
            ],
        }

        response = self.client.request("DELETE", url, json=payload, headers=headers)
        response.raise_for_status()

        if response.content:
            data = response.json()
            if data.get("errorCode") != 0:
                raise Exception(f"delete_incidents failed: {data.get('msg') or data.get('message')}")

        self.log.info(f"Deleted {len(payload['incidents'])} incident type(s) for site {site_id}")
        
    def set_anomaly_notification(
        self,
        site_id: str,
        alert_email_enable: bool = True,
        delay_enable: bool = False,
        delay: int = 1,
        event_object_type: dict | None = None,
        event_category: dict | None = None,
        event_level: dict | None = None,
    ) -> None:
        """Update anomaly notification settings for a site (PATCH)."""
        url = f"{self.base_url}/openapi/v1/{self.omadac_id}/sites/{site_id}/anomaly/notification"
        payload = {
            "alertEmailSetting": {
                "alertEmailEnable": alert_email_enable,
                "delayEnable": delay_enable,
                "delay": delay,
            },
            "email": {
                "eventObjectType": event_object_type or {
                    "gateway": True,
                    "switch": True,
                    "ap": True,
                    "wiredClient": True,
                    "wirelessClient": True,
                },
                "eventCategory": event_category or {
                    "access": True,
                    "authentication": True,
                    "roaming": True,
                    "wirelessNetwork": True,
                    "wiredNetwork": True,
                    "link": True,
                    "wanAndServices": True,
                    "deviceStatus": True,
                    "security": True,
                },
                "eventLevel": event_level or {
                    "critical": True,
                    "error": True,
                    "warning": True,
                    "info": True,
                },
            },
        }

        response = self.client.patch(url, json=payload, headers=self._auth_headers())
        response.raise_for_status()

        if response.content:
            data = response.json()
            if data.get("errorCode") != 0:
                raise Exception(f"set_anomaly_notification failed: {data.get('msg') or data.get('message')}")

        self.log.info(f"Anomaly notification settings updated for site {site_id}")    

    # -------------------------------------------------------------------------
    # Sites
    # -------------------------------------------------------------------------

    def create_site(
        self,
        name: str,
        region: str,
        time_zone: str,
        scenario: str,
        device_username: str,
        device_password: str,
        tag_ids: list[str] | None = None,
        support_es: bool = False,
        support_l2: bool = True,
    ) -> str:
        """Create a site and return its siteId."""
        url = f"{self.base_url}/{self.omadac_id}/api/v2/sites"
        payload = {
            "name": name,
            "region": region,
            "timeZone": time_zone,
            "scenario": scenario,
            "deviceAccountSetting": {
                "username": device_username,
                "password": device_password,
            },
            "tagIds": tag_ids or [],
            "supportES": support_es,
            "supportL2": support_l2,
        }

        response = self.client.post(url, json=payload, headers=self._auth_headers())
        response.raise_for_status()

        data = response.json()
        if data.get("errorCode") != 0:
            raise Exception(f"create_site failed: {data.get('msg') or data.get('message')}")

        site_id = data.get("result", {}).get("siteId")
        if not site_id:
            raise Exception("create_site response missing siteId")

        self.log.info(f"Site created — siteId: {site_id}")
        return site_id

    def delete_site(self, site_id: str) -> None:
        """Delete a site by its siteId."""
        url = f"{self.base_url}/{self.omadac_id}/api/v2/sites/{site_id}"
        response = self.client.request("DELETE", url, headers=self._auth_headers())
        response.raise_for_status()

        if response.content:
            data = response.json()
            if data.get("errorCode") != 0:
                raise Exception(f"delete_site failed: {data.get('msg') or data.get('message')}")

        self.log.info(f"Site deleted — siteId: {site_id}")