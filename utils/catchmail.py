import re
import time
from typing import List, Optional, Tuple

import requests
from lxml import html

class CatchMail:
    """CatchMail.io is a free, no-auth temporary email service.

    API workflow:
    - List mailbox messages: GET /api/v1/mailbox?address={email}
    - Get single message:    GET /api/v1/message/{message_id}?mailbox={email}

    No API token is required — both endpoints are unauthenticated.
    """

    BASE_URL = "https://api.catchmail.io/api/v1"

    def __init__(self, email_address: str) -> None:
        self.email_address = email_address        

    @staticmethod
    def _sanitize_email(value: str) -> str:
        """Allow only characters valid in an email address for query-param safety."""
        return re.sub(r"[^a-zA-Z0-9_\-@\.]", "", value)

    @staticmethod
    def _sanitize_id(value: str) -> str:
        """Allow only alphanumeric and separator characters for URL path segments.

        Handles CatchMail message ID format: e.g. 20260417T220030-2234
        """
        return re.sub(r"[^a-zA-Z0-9_\-]", "", value)

    def get_all_emails(self) -> List[dict]:
        """Return all messages in the mailbox.

        GET /api/v1/mailbox?address={email}
        Returns an empty list if the mailbox is empty or the request fails.
        """
        safe_address = self._sanitize_email(self.email_address)
        response = requests.get(
            f"{self.BASE_URL}/mailbox",
            params={"address": safe_address},
        )

        if response.status_code != 200:
            # log.write_log(
            #     "warning",
            #     f"Failed to fetch mailbox for {safe_address}: "
            #     f"{response.status_code} - {response.text}",
            # )
            return []

        try:
            data = response.json()
        except ValueError as exc:
            raise Exception(
                f"Failed to parse mailbox JSON for {safe_address}: {exc}"
            ) from exc

        if isinstance(data, list):
            return data

        if isinstance(data, dict):
            for key in ("messages", "items", "data", "results"):
                messages = data.get(key)
                if isinstance(messages, list):
                    return messages

        return []

    def get_latest_email(self) -> Tuple[str, str, str]:
        """Fetch the most recent message and return (id, subject, html_body).

        Waits 5 seconds to allow email delivery before fetching.
        """
        time.sleep(5)

        emails = self.get_all_emails()
        if not emails:
            raise Exception(f"No email found in mailbox: {self.email_address}")

        latest = emails[0]
        email_id = str(latest.get("id") or "")
        if not email_id:
            raise Exception("Latest email does not contain an id field")

        email_subject = str(latest.get("subject") or "")
        email_body_html = self.get_email_html_body(email_id)
        return email_id, email_subject, email_body_html

    def get_email_content(self, message_id: str) -> str:
        """Return the raw HTML content for a single message.

        GET /api/v1/message/{message_id}?mailbox={email}
        The response body.html field contains the full HTML email body.
        Falls back to body.text when HTML is absent.
        """
        safe_message_id = self._sanitize_id(message_id)
        safe_address = self._sanitize_email(self.email_address)

        response = requests.get(
            f"{self.BASE_URL}/message/{safe_message_id}",
            params={"mailbox": safe_address},
        )

        if response.status_code != 200:
            raise Exception(
                "Failed to get email content "
                f"({response.status_code}) for message {safe_message_id}: {response.text}"
            )

        data = response.json() if response.content else {}

        body = data.get("body") or {}
        html_content = body.get("html") or body.get("text") or ""

        if not isinstance(html_content, str) or not html_content:
            raise Exception(
                f"Email {safe_message_id} has no HTML/text body in API response"
            )

        return html_content

    def get_email_html_body(self, message_id: str) -> str:
        """Return the HTML body, narrowing to the <html> block when present."""
        raw_html = self.get_email_content(message_id)
        match = re.search(r"(<html[\s\S]*?</html>)", raw_html, flags=re.IGNORECASE)
        if match:
            return match.group(1)
        return raw_html

    @staticmethod
    def verify_email_body_contains(email_body: str, text: str) -> bool:
        doc = html.fromstring(email_body)
        return text in doc.text_content()

    
    # Example regex pattern for extracting a URL from the email body:
    #    r'(https://\w+-id-\w+\.tplinkcloud\.com[^"]+)'
    
    @staticmethod
    def get_link_by_regex_pattern(email_body: str, pattern: str) -> str:
        match = re.search(pattern, email_body, flags=re.DOTALL)
        if not match:
            raise Exception("The link is not found")
        return match.group(1)

    @staticmethod
    def get_mfa_email_verification_code(email_body: str) -> str:
        pattern = r">\s*(\d{6})\s*<"
        match = re.search(pattern, email_body)
        if not match:
            raise ValueError("Verification code not found in HTML content")
        return match.group(1)     
    
    @staticmethod
    def get_link_by_text(email_body: str, text: str) -> Optional[str]:
        html_doc = html.fromstring(email_body)
        # Use lxml variable substitution to avoid XPath injection from quotes in `text`
        node = html_doc.xpath("//a[contains(text(), $t)]", t=text)
        if not node:
            return None
        return node[0].get("href")

    def delete_all_emails(self) -> None:        
        safe_address = self._sanitize_email(self.email_address)
        for email in self.get_all_emails():
            email_id = self._sanitize_id(str(email.get("id") or ""))
            if email_id:
                requests.delete(
                    f"{self.BASE_URL}/message/{email_id}",
                    params={"mailbox": safe_address},
                )
            
if __name__ == "__main__":
    
    helper = CatchMail("omada_controller_qa@catchmail.io")
    
    # email_id, email_subject, body_html = helper.get_latest_email()
    # print(f"Subject: {body_html}")
    # print(helper.get_link_by_text(body_html, "Accept Invitation"))
    
    helper.delete_all_emails()
