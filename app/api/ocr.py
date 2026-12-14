"""OCR API stub — authenticated, not whitelisted."""

from fastapi import APIRouter, Depends

from app.auth.deps import CurrentUser, get_current_user, require_permission

router = APIRouter(
    prefix="/api/ocr",
    tags=["ocr"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/ping")
def ocr_ping(user: CurrentUser = Depends(require_permission("ocr", "read"))):
    return {"success": True, "data": {"ok": True, "account_id": user.account_id}}
