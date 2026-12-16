"""OPenSky connection manager"""

import datetime
import requests


class TokenManager:
    """TokenMAnager dedicated to opensky"""

    def __init__(self, client_id, client_secret):
        self.token = None
        self.expires_at = None
        self.client_id = client_id
        self.client_secret = client_secret

    def get_token(self):
        """Return a valid access token, refreshing automatically if needed."""
        if self.token and self.expires_at and datetime.datetime.now() < self.expires_at:
            return self.token
        return self._refresh()

    def _refresh(self):
        """Fetch a new access token from the OpenSky authentication server."""
        r = requests.post(
            "https://auth.opensky-network.org/"
            + "auth/realms/opensky-network/protocol/openid-connect/token",
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
            },
            timeout=2,
        )
        r.raise_for_status()

        data = r.json()
        self.token = data["access_token"]
        expires_in = data.get("expires_in", 1800)
        self.expires_at = datetime.datetime.now() + datetime.timedelta(
            seconds=expires_in - 30
        )
        return self.token

    def headers(self):
        """Return request headers with a valid Bearer token."""
        return {"Authorization": f"Bearer {self.get_token()}"}
