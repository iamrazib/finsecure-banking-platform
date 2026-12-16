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

    # Dashboard permissions
    ("DASHBOARD_VIEW", "View Dashboard", "DASHBOARD"),

    # User management permissions
    ("USER_VIEW", "View Users", "USER"),
    ("USER_CREATE", "Create User", "USER"),
    ("USER_UPDATE", "Update User", "USER"),

    # Security permissions
    ("ROLE_ASSIGN", "Assign Roles", "SECURITY"),

    # Account permissions
    ("ACCOUNT_VIEW", "View Accounts", "ACCOUNT"),

    # Transaction permissions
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

    # Reporting and audit permissions
    ("REPORT_VIEW", "View Reports", "REPORT"),
    ("AUDIT_VIEW", "View Audit Logs", "AUDIT"),


    # Beneficiary permissions
    (
        "BENEFICIARY_VIEW",
        "View Authorized Beneficiaries",
        "BENEFICIARY"
    ),

    (
        "BENEFICIARY_CREATE",
        "Register New Beneficiaries",
        "BENEFICIARY"
    ),

    (
        "BENEFICIARY_APPROVE",
        "Approve Pending Beneficiaries",
        "BENEFICIARY"
    ),

    (
        "BENEFICIARY_REJECT",
        "Reject Pending Beneficiaries",
        "BENEFICIARY"
    ),

    (
        "BENEFICIARY_DEACTIVATE",
        "Deactivate Active Beneficiaries",
        "BENEFICIARY"
    )

]


COMMON_PERMISSIONS = [
    "DASHBOARD_VIEW",
    "ACCOUNT_VIEW",
    "TRANSACTION_VIEW",
    "REPORT_VIEW",
    "BENEFICIARY_VIEW"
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
        "TRANSACTION_CREATE",
        "BENEFICIARY_CREATE"
    ],

    "CHECKER": COMMON_PERMISSIONS + [
        "TRANSACTION_APPROVE",
        "TRANSACTION_REJECT",
        "TRANSACTION_BULK_APPROVE",
        "BENEFICIARY_APPROVE",
        "BENEFICIARY_REJECT",
        "BENEFICIARY_DEACTIVATE"
    ],

    "AUDITOR": COMMON_PERMISSIONS + [
        "AUDIT_VIEW"
    ]

}

BENEFICIARY_PERMISSIONS = {
    "BENEFICIARY_VIEW": "View authorized beneficiaries",
    "BENEFICIARY_CREATE": "Register new beneficiaries",
    "BENEFICIARY_APPROVE": "Approve pending beneficiaries",
    "BENEFICIARY_REJECT": "Reject pending beneficiaries",
    "BENEFICIARY_DEACTIVATE": "Deactivate active beneficiaries",
}

BENEFICIARY_ROLE_PERMISSIONS = {

    "ADMIN": [
        "BENEFICIARY_VIEW",
    ],

    "MAKER": [
        "BENEFICIARY_VIEW",
        "BENEFICIARY_CREATE",
    ],

    "CHECKER": [
        "BENEFICIARY_VIEW",
        "BENEFICIARY_APPROVE",
        "BENEFICIARY_REJECT",
        "BENEFICIARY_DEACTIVATE",
    ],

    "AUDITOR": [
        "BENEFICIARY_VIEW",
    ],

}

def seed_identity():

    with SessionLocal() as db:

        try:

            roles = {}
            permissions = {}
            new_roles = 0
            new_permissions = 0
            new_mappings = 0

            # Insert missing roles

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
                    new_roles += 1

                    print(f"Role created: {name}")

                roles[name] = role

            # Insert missing permissions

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
                    new_permissions += 1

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
                        new_mappings += 1

                        print(
                            f"Permission assigned: "
                            f"{role_name} -> {code}"
                        )

            db.commit()

            print("-" * 55)
            print("Identity seeding completed!")
            print(f"Configured roles: {len(roles)}")
            print(
                f"Configured permissions: "
                f"{len(permissions)}"
            )

            print(f"New roles created: {new_roles}")

            print(
                f"New permissions created: "
                f"{new_permissions}"
            )

            print(
                f"New role-permission mappings: "
                f"{new_mappings}"
            )

            print("-" * 55)
            print("ROLE PERMISSION SUMMARY")
            print("-" * 55)

            for role_name in ROLES:
                role = roles[role_name]
                print(
                    f"{role_name}: "
                    f"{len(role.permissions)} permissions"
                )

            print("-" * 55)

        except Exception:
            db.rollback()
            print("Identity seeding failed!")
            raise


if __name__ == "__main__":

    seed_identity()