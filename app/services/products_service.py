import httpx
from fastapi import HTTPException, status
from app.config import PRODUCTS_API_URL


def block_user_products(user_id: int):
    _patch_products(f"{PRODUCTS_API_URL}/products/blockSeller/{user_id}")


def unblock_user_products(user_id: int):
    _patch_products(f"{PRODUCTS_API_URL}/products/unblockSeller/{user_id}")


def _patch_products(url: str):
    try:
        response = httpx.patch(url, headers={"X-User-Admin": "true"})
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Products service error: {e.response.status_code}",
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Products service is unavailable",
        )
