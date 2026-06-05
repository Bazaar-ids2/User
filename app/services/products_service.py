import random
import time

import httpx
from fastapi import HTTPException, status
from app.config import PRODUCTS_API_URL

_MAX_RETRIES = 4
_BASE_DELAY = 1.0


def block_user_products(user_id: int):
    _patch_products(f"{PRODUCTS_API_URL}/products/blockSeller/{user_id}")


def unblock_user_products(user_id: int):
    _patch_products(f"{PRODUCTS_API_URL}/products/unblockSeller/{user_id}")


def _patch_products(url: str):
    last_exc: Exception | None = None

    for attempt in range(_MAX_RETRIES):
        try:
            response = httpx.patch(url, headers={"X-User-Admin": "true"})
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
