from sqlalchemy import select

from app.db.session import SessionLocal

from app.models import Role, Permission


ROLES = {
    "ADMIN": "System Administrator",
    "MAKER": "Transaction Initiator",
    "CHECKER": "Transaction Authorizer",
    "AUDITOR": "Audit and Compliance User"
}


PERMISSIONS = [

    ("DASHBOARD_VIEW", "View Dashboard", "DASHBOARD"),

    ("USER_VIEW", "View Users", "USER"),
    ("USER_CREATE", "Create User", "USER"),
    ("USER_UPDATE", "Update User", "USER"),

    ("ROLE_ASSIGN", "Assign Roles", "SECURITY"),

    ("ACCOUNT_VIEW", "View Accounts", "ACCOUNT"),

    (
        "TRANSACTION_CREATE",
        "Create Transaction",
        "TRANSACTION"
    ),

    (
        "TRANSACTION_VIEW",
        "View Transactions",
        "TRANSACTION"
    ),

    (
        "TRANSACTION_APPROVE",
        "Approve Transaction",
        "TRANSACTION"
    ),

    (
        "TRANSACTION_REJECT",
        "Reject Transaction",
        "TRANSACTION"
    ),

    (
        "TRANSACTION_BULK_APPROVE",
        "Approve Multiple Transactions",
        "TRANSACTION"
    ),

    ("REPORT_VIEW", "View Reports", "REPORT"),
    ("AUDIT_VIEW", "View Audit Logs", "AUDIT")

]


COMMON_PERMISSIONS = [
    "DASHBOARD_VIEW",
    "ACCOUNT_VIEW",
    "TRANSACTION_VIEW",
    "REPORT_VIEW"
]


ROLE_PERMISSIONS = {

    "ADMIN": COMMON_PERMISSIONS + [
        "USER_VIEW",
        "USER_CREATE",
        "USER_UPDATE",
        "ROLE_ASSIGN",
        "AUDIT_VIEW"
    ],

    "MAKER": COMMON_PERMISSIONS + [
        "TRANSACTION_CREATE"
    ],

    "CHECKER": COMMON_PERMISSIONS + [
        "TRANSACTION_APPROVE",
        "TRANSACTION_REJECT",
        "TRANSACTION_BULK_APPROVE"
    ],

    "AUDITOR": COMMON_PERMISSIONS + [
        "AUDIT_VIEW"
    ]

}


def seed_identity():

    with SessionLocal() as db:

        try:

            roles = {}
            permissions = {}

            # Insert roles

            for name, description in ROLES.items():

                role = db.scalar(
                    select(Role).where(
                        Role.name == name
                    )
                )

                if role is None:

                    role = Role(
                        name=name,
                        description=description
                    )

                    db.add(role)

                    print(f"Role created: {name}")

                roles[name] = role

            # Insert permissions

            for code, name, module in PERMISSIONS:

                permission = db.scalar(
                    select(Permission).where(
                        Permission.code == code
                    )
                )

                if permission is None:

                    permission = Permission(
                        code=code,
                        name=name,
                        module=module
                    )

                    db.add(permission)

                    print(
                        f"Permission created: {code}"
                    )

                permissions[code] = permission

            db.flush()

            # Assign missing role permissions

            for role_name, permission_codes in (
                ROLE_PERMISSIONS.items()
            ):

                role = roles[role_name]

                existing_codes = {
                    p.code for p in role.permissions
                }

                for code in permission_codes:

                    if code not in existing_codes:

                        role.permissions.append(
                            permissions[code]
                        )

                        existing_codes.add(code)

            db.commit()

            print("-" * 45)
            print("Identity seeding completed!")
            print(f"Configured roles: {len(roles)}")
            print(
                f"Configured permissions: "
                f"{len(permissions)}"
            )

        except Exception:

            db.rollback()

            print("Identity seeding failed!")

            raise


if __name__ == "__main__":

    seed_identity()