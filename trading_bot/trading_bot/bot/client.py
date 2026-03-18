import hashlib
import hmac
import time
from decimal import Decimal
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("client")


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    # ------------------------------------------------------------------ #
    #  Internal helpers                                                    #
    # ------------------------------------------------------------------ #

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False,
    ) -> Dict[str, Any]:
        url = f"{BASE_URL}{endpoint}"
        params = params or {}

        if signed:
            params = self._sign(params)

        logger.debug("REQUEST  %s %s | params=%s", method.upper(), endpoint, params)

        try:
            resp = self.session.request(method, url, params=params)
            logger.debug("RESPONSE %s | status=%s | body=%s", endpoint, resp.status_code, resp.text[:500])

            data = resp.json()

            if resp.status_code != 200:
                code = data.get("code", resp.status_code)
                msg = data.get("msg", resp.text)
                logger.error("API ERROR code=%s msg=%s", code, msg)
                raise BinanceAPIError(code, msg)

            return data

        except requests.exceptions.ConnectionError as exc:
            logger.error("Network failure: %s", exc)
            raise NetworkError(f"Cannot reach Binance testnet: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out: %s", exc)
            raise NetworkError(f"Request timed out: {exc}") from exc

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def get_exchange_info(self) -> Dict[str, Any]:
        return self._request("GET", "/fapi/v1/exchangeInfo")

    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        return self._request("GET", "/fapi/v1/ticker/price", {"symbol": symbol})

    def place_order(self, **kwargs) -> Dict[str, Any]:
        """
        Place a futures order.  kwargs are passed straight to the REST API
        after adding timestamp + signature.
        """
        return self._request("POST", "/fapi/v1/order", params=kwargs, signed=True)

    def get_account(self) -> Dict[str, Any]:
        return self._request("GET", "/fapi/v2/account", signed=True)


# ------------------------------------------------------------------ #
#  Custom exceptions                                                   #
# ------------------------------------------------------------------ #

class BinanceAPIError(Exception):
    def __init__(self, code: Any, msg: str):
        self.code = code
        self.msg = msg
        super().__init__(f"[{code}] {msg}")


class NetworkError(Exception):
    pass
