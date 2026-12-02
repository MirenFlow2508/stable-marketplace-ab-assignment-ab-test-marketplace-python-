"""A small marketplace handoff service with a stable experiment bucket."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable


BASE_URL = "https://api.infrai.cc"
# Canonical capability spelling: infrai.flags.get_value


class InfraiError(RuntimeError):
    """A business result returned in Infrai's response envelope."""

    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    """Minimal envelope-aware client for the two calls used by this service."""

    def __init__(self, api_key: str, opener: Callable[..., Any] | None = None):
        self.api_key = api_key
        self.opener = opener or urllib.request.urlopen

    def _request(self, method: str, path: str, query: dict[str, str]) -> dict[str, Any]:
        url = f"{BASE_URL}{path}?{urllib.parse.urlencode(query)}"
        request = urllib.request.Request(
            url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            method=method,
        )
        for attempt in range(4):
            try:
                response = self.opener(request, timeout=30)
                status = response.status
                body = json.loads(response.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as exc:
                status = exc.code
                body = json.loads(exc.read().decode("utf-8"))
                if status == 429 and attempt < 3:
                    delay = float(exc.headers.get("Retry-After", 2**attempt))
                    time.sleep(delay)
                    continue
                break
        if not body.get("ok"):
            error = body.get("error") or {}
            raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
        return body.get("data") or {}

    def get_flag_value(self, key: str, user_id: str) -> dict[str, Any]:
        return self._request("GET", f"/v1/flags/get_value/{key}", {"user_id": user_id})

    def get_user(self, user_id: str) -> dict[str, Any]:
        return self._request("GET", f"/v1/auth/user/get/{user_id}", {})


@dataclass(frozen=True)
class SellerAsset:
    sku: str
    title: str
    quantity: int


@dataclass(frozen=True)
class BuyerUpdate:
    user_id: str
    email: str
    message: str


@dataclass(frozen=True)
class OrderHandoff:
    order_id: str
    seller: SellerAsset
    buyer: BuyerUpdate
    experience: str


def build_handoff(
    order_id: str,
    seller: SellerAsset,
    buyer: BuyerUpdate,
    flag_value: Any,
) -> OrderHandoff:
    """Make the business decision visible: a flag value selects one experience."""
    experience = "guided-checkout" if str(flag_value).lower() in {"true", "b", "guided-checkout"} else "standard-checkout"
    return OrderHandoff(order_id, seller, buyer, experience)


def load_handoff(client: InfraiClient, order_id: str, seller: SellerAsset, buyer: BuyerUpdate, flag_key: str) -> OrderHandoff:
    client.get_user(buyer.user_id)
    value = client.get_flag_value(flag_key, buyer.user_id)
    return build_handoff(order_id, seller, buyer, value.get("value", value.get("default_value", False)))


def main() -> None:
    api_key = os.environ["INFRAI_API_KEY"]
    user_id = os.environ["INFRAI_USER_ID"]
    flag_key = os.environ["INFRAI_FLAG_KEY"]
    buyer = BuyerUpdate(user_id, os.environ["BUYER_EMAIL"], "Your order is ready for handoff.")
    handoff = load_handoff(InfraiClient(api_key), os.environ["ORDER_ID"], SellerAsset(os.environ["SELLER_SKU"], os.environ["SELLER_TITLE"], 1), buyer, flag_key)
    print(json.dumps(handoff.__dict__, default=lambda item: item.__dict__, indent=2))


if __name__ == "__main__":
    main()
