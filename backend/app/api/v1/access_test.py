from fastapi import APIRouter, Depends

from app.models import User

from app.core.dependencies import (
    require_permission
)


router = APIRouter(

    prefix="/api/v1/access-test",

    tags=["Authorization Tests"]

)


@router.get("/admin")
def admin_access(

    current_user: User = Depends(

        require_permission("USER_CREATE")

    )

):

    return {

        "message": "Admin permission granted",

        "username": current_user.username

    }


@router.get("/maker")
def maker_access(

    current_user: User = Depends(

        require_permission("TRANSACTION_CREATE")

    )

):

    return {

        "message": "Maker permission granted",

        "username": current_user.username

    }


@router.get("/checker")
def checker_access(

    current_user: User = Depends(

        require_permission("TRANSACTION_APPROVE")

    )

):

    return {

        "message": "Checker permission granted",

        "username": current_user.username

    }


@router.get("/auditor")
def auditor_access(

    current_user: User = Depends(

        require_permission("AUDIT_VIEW")

    )

):

    return {

        "message": "Audit permission granted",

        "username": current_user.username

    }