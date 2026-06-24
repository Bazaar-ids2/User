import random
import time

import httpx
from fastapi import HTTPException, status
from app.config import PRODUCTS_API_URL

_MAX_RETRIES = 4
_BASE_DELAY = 1.0


def block_user_products(user_id: int, authorization: str = None):
    _patch_products(f"{PRODUCTS_API_URL}/products/blockSeller/{user_id}", authorization)


def unblock_user_products(user_id: int, authorization: str = None):
    _patch_products(f"{PRODUCTS_API_URL}/products/unblockSeller/{user_id}", authorization)


def _patch_products(url: str, authorization: str = None):
    last_exc: Exception | None = None
    headers = {"X-User-Admin": "true"}
    if authorization:
        headers["Authorization"] = authorization

    for attempt in range(_MAX_RETRIES):
        try:
            response = httpx.patch(url, headers=headers)
            response.raise_for_status()
            return
        except httpx.HTTPStatusError as e:
            if e.response.status_code < 500:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"Products service error: {e.response.status_code}",
                )
            last_exc = e
        except httpx.RequestError as e:
            last_exc = e

        if attempt < _MAX_RETRIES - 1:
            cap = _BASE_DELAY * (2 ** attempt)
            time.sleep(random.uniform(0, cap))  # nosec B311

    if isinstance(last_exc, httpx.HTTPStatusError):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Products service error: {last_exc.response.status_code}",
        )
    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="Products service is unavailable",
    )
