from fastapi import (
    APIRouter,
    Depends,
    Query,
    Path,
    Response
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.core.dependencies import require_permission

from app.models import User

from app.services.beneficiary_service import (
    BeneficiaryService
)

from app.schemas.beneficiary import (
    BeneficiaryStatus,
    BeneficiaryFilter,
    BeneficiaryCreateRequest,
    BeneficiaryReviewRequest,
    BeneficiaryRejectRequest,
    BeneficiaryResponse,
    BeneficiaryListResponse,
    BeneficiarySummaryResponse,
    BeneficiaryActionResponse
)


router = APIRouter(

    prefix="/api/v1/beneficiaries",

    tags=["Beneficiaries"]

)


# ------------------------------------------------
# Beneficiary listing
# ------------------------------------------------

@router.get(
    "",
    response_model=BeneficiaryListResponse
)
def list_beneficiaries(

    response: Response,

    search: str | None = Query(
        default=None,
        max_length=100
    ),

    source_account_id: int | None = Query(
        default=None,
        gt=0
    ),

    status: BeneficiaryStatus | None = Query(
        default=None
    ),

    page: int = Query(
        default=1,
        ge=1,
        le=100000
    ),

    page_size: int = Query(
        default=10,
        ge=1,
        le=100
    ),

    current_user: User = Depends(
        require_permission("BENEFICIARY_VIEW")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    filters = BeneficiaryFilter(

        search=search,

        source_account_id=source_account_id,

        status=status,

        page=page,

        page_size=page_size

    )

    return BeneficiaryService(db).list_beneficiaries(

        current_user,

        filters

    )


# ------------------------------------------------
# Beneficiary summary
# ------------------------------------------------

@router.get(
    "/summary",
    response_model=BeneficiarySummaryResponse
)
def get_summary(

    response: Response,

    current_user: User = Depends(
        require_permission("BENEFICIARY_VIEW")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    return BeneficiaryService(db).get_summary(
        current_user
    )


# ------------------------------------------------
# Checker pending approval queue
# ------------------------------------------------

@router.get(
    "/pending",
    response_model=BeneficiaryListResponse
)
def get_pending_beneficiaries(

    response: Response,

    page: int = Query(
        default=1,
        ge=1,
        le=100000
    ),

    page_size: int = Query(
        default=10,
        ge=1,
        le=100
    ),

    current_user: User = Depends(
        require_permission("BENEFICIARY_APPROVE")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    filters = BeneficiaryFilter(

        status="PENDING",

        page=page,

        page_size=page_size

    )

    return BeneficiaryService(db).list_beneficiaries(

        current_user,

        filters,

        approval_only=True

    )


# ------------------------------------------------
# Beneficiary details
# ------------------------------------------------

@router.get(
    "/{beneficiary_id}",
    response_model=BeneficiaryResponse
)
def get_beneficiary_details(

    response: Response,

    beneficiary_id: int = Path(gt=0),

    current_user: User = Depends(
        require_permission("BENEFICIARY_VIEW")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    return BeneficiaryService(db).get_details(

        current_user,

        beneficiary_id

    )


# ------------------------------------------------
# Beneficiary action history
# ------------------------------------------------

@router.get(
    "/{beneficiary_id}/history",
    response_model=list[BeneficiaryActionResponse]
)
def get_beneficiary_history(

    response: Response,

    beneficiary_id: int = Path(gt=0),

    current_user: User = Depends(
        require_permission("BENEFICIARY_VIEW")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    return BeneficiaryService(db).get_history(

        current_user,

        beneficiary_id

    )


# ------------------------------------------------
# Maker registration
# ------------------------------------------------

@router.post(
    "",
    response_model=BeneficiaryResponse,
    status_code=201
)
def create_beneficiary(

    request: BeneficiaryCreateRequest,

    response: Response,

    current_user: User = Depends(
        require_permission("BENEFICIARY_CREATE")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    return BeneficiaryService(db).create_beneficiary(

        current_user,

        request

    )


# ------------------------------------------------
# Checker approval
# ------------------------------------------------

@router.post(
    "/{beneficiary_id}/approve",
    response_model=BeneficiaryResponse
)
def approve_beneficiary(

    request: BeneficiaryReviewRequest,

    response: Response,

    beneficiary_id: int = Path(gt=0),

    current_user: User = Depends(
        require_permission("BENEFICIARY_APPROVE")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    return BeneficiaryService(db).approve_beneficiary(

        current_user,

        beneficiary_id,

        request.remarks

    )


# ------------------------------------------------
# Checker rejection
# ------------------------------------------------

@router.post(
    "/{beneficiary_id}/reject",
    response_model=BeneficiaryResponse
)
def reject_beneficiary(

    request: BeneficiaryRejectRequest,

    response: Response,

    beneficiary_id: int = Path(gt=0),

    current_user: User = Depends(
        require_permission("BENEFICIARY_REJECT")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    return BeneficiaryService(db).reject_beneficiary(

        current_user,

        beneficiary_id,

        request.remarks

    )


# ------------------------------------------------
# Checker deactivation
# ------------------------------------------------

@router.post(
    "/{beneficiary_id}/deactivate",
    response_model=BeneficiaryResponse
)
def deactivate_beneficiary(

    request: BeneficiaryRejectRequest,

    response: Response,

    beneficiary_id: int = Path(gt=0),

    current_user: User = Depends(
        require_permission("BENEFICIARY_DEACTIVATE")
    ),

    db: Session = Depends(get_db)

):

    response.headers["Cache-Control"] = "no-store"

    return BeneficiaryService(db).deactivate_beneficiary(

        current_user,

        beneficiary_id,

        request.remarks

    )