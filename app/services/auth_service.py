from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.company import Company
from app.models.user import User
from app.schemas.auth import CompanyOwnerRegister
from app.core.security import hash_password

from app.core.security import verify_password, create_access_token
from app.schemas.auth import LoginRequest


def register_company_owner(
    db: Session,
    data: CompanyOwnerRegister
):
    # Check if company email already exists
    existing_company = db.scalar(
        select(Company).where(
            Company.email == data.company_email
        )
    )

    if existing_company:
        raise ValueError("Company email already registered")

    # Check if user email already exists
    existing_user = db.scalar(
        select(User).where(
            User.email == data.email
        )
    )

    if existing_user:
        raise ValueError("User email already registered")

    try:
        # Create company
        company = Company(
            name=data.company_name,
            email=str(data.company_email)
        )

        db.add(company)
        db.flush()

        # Create owner account
        user = User(
            company_id=company.id,
            name=data.name,
            email=str(data.email),
            password_hash=hash_password(data.password),
            role="owner"
        )

        db.add(user)

        # Save both records together
        db.commit()

        db.refresh(company)
        db.refresh(user)

        return company, user

    except Exception:
        db.rollback()
        raise



def login_user(db: Session, data: LoginRequest):
    # 1. Find user by email
    user = db.scalar(
        select(User).where(User.email == str(data.email))
    )

    # 2. Check whether user exists
    if not user:
        raise ValueError("Invalid email or password")

    # 3. Verify password
    if not verify_password(data.password, user.password_hash):
        raise ValueError("Invalid email or password")

    # 4. Check whether account is active
    if not user.is_active:
        raise ValueError("Your account is inactive")

    # 5. Generate JWT token
    access_token = create_access_token(str(user.id))

    return access_token, user
