"""
Meta Graph API client for Instagram Private Replies, Messaging, and User Profile Verification.
Strictly distinguishes followers, non-followers, and unknown/error states.
"""

from enum import Enum
import logging
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from security import mask_token

logger = logging.getLogger("automation.meta_client")


class FollowerStatus(Enum):
    FOLLOWER = "FOLLOWER"            # is_user_follow_business == True
    NON_FOLLOWER = "NON_FOLLOWER"    # is_user_follow_business == False
    UNKNOWN = "UNKNOWN"              # Error, missing field, rate limit, or invalid token


class MetaGraphClient:
    def __init__(self, access_token: str, api_version: str = "v21.0", timeout: int = 10):
        self.access_token = access_token
        self.api_version = api_version
        self.base_url = f"https://graph.facebook.com/{api_version}"
        self.timeout = timeout

        # Session with bounded retries for idempotent/safe requests
        self.session = requests.Session()
        retries = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["GET", "POST"]
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retries))

    def _auth_params(self, extra_params: dict | None = None) -> dict:
        """Helper to attach access token safely."""
        params = {"access_token": self.access_token}
        if extra_params:
            params.update(extra_params)
        return params

    def get_user_profile(self, igsid: str) -> dict:
        """
        Query Meta Instagram User Profile API for follow relationship.
        Documented endpoint: GET /{IGSID}?fields=is_user_follow_business,name,username
        
        NON-NEGOTIABLE CRITERION:
        - Must strictly verify `is_user_follow_business`.
        - Never assume or invent follower status.
        """
        if not igsid:
            return {"status": FollowerStatus.UNKNOWN, "error": "Missing IGSID"}

        url = f"{self.base_url}/{igsid}"
        params = self._auth_params({"fields": "is_user_follow_business,name,username"})

        try:
            res = self.session.get(url, params=params, timeout=self.timeout)
            logger.info(f"User Profile API query for IGSID {igsid} returned HTTP {res.status_code}")

            if res.status_code == 200:
                data = res.json()
                if "is_user_follow_business" in data:
                    raw_follow = data["is_user_follow_business"]
                    if raw_follow is True:
                        return {
                            "status": FollowerStatus.FOLLOWER,
                            "name": data.get("name"),
                            "username": data.get("username"),
                            "raw": data
                        }
                    elif raw_follow is False:
                        return {
                            "status": FollowerStatus.NON_FOLLOWER,
                            "name": data.get("name"),
                            "username": data.get("username"),
                            "raw": data
                        }
                
                logger.warning(f"Field 'is_user_follow_business' missing in User Profile response: {data}")
                return {
                    "status": FollowerStatus.UNKNOWN,
                    "error": "Field 'is_user_follow_business' missing in response",
                    "raw": data
                }

            elif res.status_code == 429:
                logger.error(f"Meta Graph API Rate Limit exceeded (HTTP 429) for IGSID {igsid}")
                return {"status": FollowerStatus.UNKNOWN, "error": "Rate limit exceeded (HTTP 429)"}
            elif res.status_code in (400, 401, 403):
                logger.error(f"Meta Graph API Auth/Permission Error (HTTP {res.status_code}): {res.text}")
                return {"status": FollowerStatus.UNKNOWN, "error": f"API Error HTTP {res.status_code}: {res.text}"}
            else:
                logger.error(f"Meta Graph API unexpected error HTTP {res.status_code}: {res.text}")
                return {"status": FollowerStatus.UNKNOWN, "error": f"HTTP {res.status_code}"}

        except requests.RequestException as e:
            logger.error(f"Network error querying User Profile API for IGSID {igsid}: {e}")
            return {"status": FollowerStatus.UNKNOWN, "error": str(e)}

    def send_private_reply(self, comment_id: str, message: str) -> dict:
        """
        Send a one-time private reply to a comment using recipient: {comment_id: ...}.
        Documented endpoint: POST /me/messages
        """
        if not comment_id or not message:
            return {"success": False, "error": "Missing comment_id or message"}

        url = f"{self.base_url}/me/messages"
        payload = {
            "recipient": {"comment_id": comment_id},
            "message": {"text": message}
        }
        params = self._auth_params()

        try:
            res = self.session.post(url, json=payload, params=params, timeout=self.timeout)
            if res.status_code == 200:
                data = res.json()
                msg_id = data.get("message_id")
                logger.info(f"Private reply sent for comment {comment_id} (msg_id: {msg_id})")
                return {"success": True, "message_id": msg_id, "data": data}
            else:
                logger.error(f"Private reply failed for comment {comment_id} (HTTP {res.status_code}): {res.text}")
                return {"success": False, "status_code": res.status_code, "error": res.text}
        except requests.RequestException as e:
            logger.error(f"Network error sending private reply for comment {comment_id}: {e}")
            return {"success": False, "error": str(e)}

    def send_direct_message(self, igsid: str, message: str) -> dict:
        """
        Send a direct message to a user within the 24h messaging window using recipient: {id: IGSID}.
        Documented endpoint: POST /me/messages
        """
        if not igsid or not message:
            return {"success": False, "error": "Missing igsid or message"}

        url = f"{self.base_url}/me/messages"
        payload = {
            "recipient": {"id": igsid},
            "message": {"text": message}
        }
        params = self._auth_params()

        try:
            res = self.session.post(url, json=payload, params=params, timeout=self.timeout)
            if res.status_code == 200:
                data = res.json()
                msg_id = data.get("message_id")
                logger.info(f"Direct message sent to IGSID {igsid} (msg_id: {msg_id})")
                return {"success": True, "message_id": msg_id, "data": data}
            else:
                logger.error(f"Direct message failed for IGSID {igsid} (HTTP {res.status_code}): {res.text}")
                return {"success": False, "status_code": res.status_code, "error": res.text}
        except requests.RequestException as e:
            logger.error(f"Network error sending DM to IGSID {igsid}: {e}")
            return {"success": False, "error": str(e)}

    def post_comment_reply(self, comment_id: str, message: str) -> dict:
        """
        Post a public comment reply.
        Documented endpoint: POST /{comment-id}/replies
        """
        if not comment_id or not message:
            return {"success": False, "error": "Missing comment_id or message"}

        url = f"{self.base_url}/{comment_id}/replies"
        payload = {"message": message}
        params = self._auth_params()

        try:
            res = self.session.post(url, json=payload, params=params, timeout=self.timeout)
            if res.status_code == 200:
                data = res.json()
                logger.info(f"Public comment reply posted to {comment_id} (reply_id: {data.get('id')})")
                return {"success": True, "id": data.get("id"), "data": data}
            else:
                logger.error(f"Public comment reply failed for {comment_id} (HTTP {res.status_code}): {res.text}")
                return {"success": False, "status_code": res.status_code, "error": res.text}
        except requests.RequestException as e:
            logger.error(f"Network error posting comment reply for {comment_id}: {e}")
            return {"success": False, "error": str(e)}
