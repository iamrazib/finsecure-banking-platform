from fastapi import (
    APIRouter,
    Depends,
    Query,
    Path,
    Response
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.core.dependencies import (
    require_permission
)

from app.models import User

from app.services.account_service import (
    AccountService
)

from app.schemas.account import (
    AccountType,
    AccountStatus,
    AccountFilter,
    AccountListResponse,
    AccountDetailResponse,
    AccountSummaryResponse,
    AccountLimitResponse,
    AccountAccessResponse
)


router = APIRouter(
    prefix="/api/v1/accounts",
    tags=["Accounts"]
)


@router.get(
    "",
    response_model=AccountListResponse
)
def list_accounts(

    response: Response,
    search: str | None = Query(
        default=None,
        max_length=100
    ),
    account_type: AccountType | None = Query(
        default=None
    ),
    status: AccountStatus | None = Query(
        default=None
    ),
    page: int = Query(
        default=1,
        ge=1
    ),
    page_size: int = Query(
        default=10,
        ge=1,
        le=100
    ),
    current_user: User = Depends(
        require_permission("ACCOUNT_VIEW")
    ),
    db: Session = Depends(get_db)
):

    filters = AccountFilter(
        search=search,
        account_type=account_type,
        status=status,
        page=page,
        page_size=page_size
    )


    response.headers["Cache-Control"] = "no-store"

    return AccountService(db).list_accounts(
        current_user=current_user,
        filters=filters
    )


@router.get(
    "/summary",
    response_model=AccountSummaryResponse
)
def get_account_summary(
    response: Response,
    current_user: User = Depends(
        require_permission("ACCOUNT_VIEW")
    ),
    db: Session = Depends(get_db)
):

    response.headers["Cache-Control"] = "no-store"

    return AccountService(db).get_summary(
        current_user
    )


@router.get(
    "/{account_id}",
    response_model=AccountDetailResponse
)
def get_account_details(
    response: Response,
    account_id: int = Path(gt=0),
    current_user: User = Depends(
        require_permission("ACCOUNT_VIEW")
    ),
    db: Session = Depends(get_db)
):

    response.headers["Cache-Control"] = "no-store"

    return AccountService(db).get_account_details(
        current_user=current_user,
        account_id=account_id
    )


@router.get(
    "/{account_id}/limits",
    response_model=AccountLimitResponse
)
def get_account_limits(
    response: Response,
    account_id: int = Path(gt=0),
    current_user: User = Depends(
        require_permission("ACCOUNT_VIEW")
    ),
    db: Session = Depends(get_db)
):

    response.headers["Cache-Control"] = "no-store"

    return AccountService(db).get_account_limits(
        current_user=current_user,
        account_id=account_id
    )


@router.get(
    "/{account_id}/access",
    response_model=AccountAccessResponse
)
def get_account_access(
    response: Response,
    account_id: int = Path(gt=0),
    current_user: User = Depends(
        require_permission("ACCOUNT_VIEW")
    ),
    db: Session = Depends(get_db)
):

    response.headers["Cache-Control"] = "no-store"

    return AccountService(db).get_account_access(
        current_user=current_user,
        account_id=account_id
    )