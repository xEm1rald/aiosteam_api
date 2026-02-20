import aiohttp
import re
from aiohttp_socks.connector import ProxyConnector
from aiohttp.resolver import ThreadedResolver
from typing import Iterable, Union, Optional, Dict, List, Any, Literal, Tuple
import urllib.parse

# Import the Pydantic models
from .models import Asset, ItemDescription, PriceInfo
from .enums import CurrencyCode, GameCode

__all__ = ("Client",)

_API_URL = 'https://steamcommunity.com'


class Client:
    _SUPPORTED_METHODS = ('GET', 'POST', 'DELETE', 'PATCH')
    ERROR_MESSAGES = {
        401: 'Unauthorized -- Your API key is wrong.',
        403: 'Forbidden -- The requested resource is hidden for administrators only.',
        404: 'Not Found -- The specified resource could not be found.',
        405: 'Method Not Allowed -- You tried to access a resource with an invalid method.',
        406: 'Not Acceptable -- You requested a format that isn\'t json.',
        410: 'Gone -- The requested resource has been removed from our servers.',
        418: 'I\'m a teapot.',
        429: 'Too Many Requests -- You\'re requesting too many resources! Slow down!',
        500: 'Internal Server Error -- We had a problem with our server. Try again later.',
        503: 'Service Unavailable -- We\'re temporarily offline for maintenance. Please try again later.',
    }

    __slots__ = (
        "proxy",
        "_connector",
        "_session"
    )

    def __init__(self, proxy: Optional[str] = None) -> None:
        self.proxy = proxy
        self._validate_proxy()

        safe_resolver = ThreadedResolver()

        if self.proxy:
            self._connector = ProxyConnector.from_url(
                self.proxy,
                ttl_dns_cache=300,
                resolver=safe_resolver
            )
        else:
            self._connector = aiohttp.TCPConnector(
                resolver=safe_resolver,
                limit_per_host=50
            )

        self._session = aiohttp.ClientSession(connector=self._connector)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self._session.close()

    async def close(self):
        await self._session.close()

    def _validate_proxy(self) -> None:
        """Validates the proxy URL format."""
        if not self.proxy:
            return
        pattern = r'^(socks5|socks4|http|https)://(\w+:\w+@)?[\w.-]+:\d+$'
        if not re.match(pattern, self.proxy):
            raise ValueError(
                f"Invalid proxy URL format: {self.proxy}. Expected format like 'socks5://user:pass@host:port'")
        port = self.proxy.split(':')[-1]
        if not port.isdigit() or not (1 <= int(port) <= 65535):
            raise ValueError(f"Invalid port in proxy URL: {port}")

    async def _request(self, method: str, parameters: str, json_data: Any = None) -> Optional[dict]:
        if method not in self._SUPPORTED_METHODS:
            raise ValueError('Unsupported HTTP method.')

        url = f'{_API_URL}{parameters}'

        async with self._session.request(method=method, url=url, ssl=False, json=json_data) as response:
            if response.status in self.ERROR_MESSAGES:
                raise Exception(self.ERROR_MESSAGES[response.status])

            if response.status != 200:
                try:
                    error_details = await response.json()
                except Exception:
                    error_details = await response.text()

                raise Exception(f'Error: {response.status}\nResponse Body: {error_details}')

            if response.content_type != 'application/json':
                raise Exception(f"Expected JSON, got {response.content_type}")

            return await response.json()


    # API routes
    async def get_inventory(
        self,
        steam_id: int,
        appid: int = 730,
        contextid: int = 2,
        count: int = 2000,
    ) -> list[Asset]:

        resp = await self._request(method="GET", parameters=f"/inventory/{steam_id}/{appid}/{contextid}?l=english&count={count}")

        descriptions = {
            (description.get("classid"), description.get("instanceid")): ItemDescription.model_validate(description)
            for description in resp.get("descriptions", [])
        }

        return [
            Asset(
                assetid=asset.get("assetid"),
                amount=asset.get("amount"),
                item_description=descriptions.get(
                    (asset.get("classid"), asset.get("instanceid"))
                )
            )
            for asset in resp.get("assets", [])
        ]

    async def get_item_price(
            self,
            market_hash_name: str,
            appid: GameCode = GameCode.CS2,
            currency: CurrencyCode = CurrencyCode.USD,  # 1 = USD, 3 = EUR, 5 = GBP
    ) -> PriceInfo:
        """
        Fetches the lowest, median, and volume data for a specific item.
        :param market_hash_name: The full name of the item (e.g., 'AK-47 | Redline (Field-Tested)')
        :param appid: Default 730 for CS
        :param currency: Currency ID
        """
        # Steam's Price Overview API
        parameters = f"/market/priceoverview/?currency={currency.value}&appid={appid.value}&market_hash_name={urllib.parse.quote(market_hash_name)}"

        resp = await self._request(
            method="GET",
            parameters=parameters,
        )

        if not resp or not resp.get("success"):
            return PriceInfo(success=False)

        resp['currency'] = currency.value

        return PriceInfo.model_validate(resp)