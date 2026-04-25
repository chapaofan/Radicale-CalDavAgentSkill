# Radicale Auth Plugin - API Key Authentication
# Compatible with Radicale 3.1.x and 3.7.x
#
# Usage in radicale config:
#   [auth]
#   type = radicale_auth_apikey
#   apikey_filename = /etc/radicale/apikeys
#
# apikeys file format (one per line):
#   sk-abc123 = morrin
#   sk-def456 = alice
#   # comments and blank lines are ignored

import os
from radicale import auth, logger


class Auth(auth.BaseAuth):
    """Authenticate via API keys.

    The password field in HTTP Basic Auth is treated as the API key.
    The login field is validated against the mapped username if provided.
    """

    def __init__(self, configuration):
        super().__init__(configuration)
        self._apikeys = {}   # apikey -> username
        self._filename = configuration.get("auth", "apikey_filename")
        self._load_keys()

    def _load_keys(self):
        self._apikeys.clear()
        if not os.path.exists(self._filename):
            logger.warning("API key file not found: %s", self._filename)
            return
        with open(self._filename, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, user = line.split("=", 1)
                key = key.strip()
                user = user.strip()
                if key and user:
                    self._apikeys[key] = user
        logger.info("API key auth: loaded %d keys from %s",
                    len(self._apikeys), self._filename)

    def _verify(self, login, password):
        """Core verification logic."""
        user = self._apikeys.get(password)
        if user:
            if not login or login == user:
                return user
        return ""

    # Compatible with Radicale < 3.7 (e.g., 3.1.x)
    def login(self, login, password):
        return self._verify(login, password)

    # Compatible with Radicale >= 3.7
    def _login(self, login, password):
        return self._verify(login, password)
