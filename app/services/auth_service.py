from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.company import Company
from app.models.user import User
from app.schemas.auth import CompanyOwnerRegister
from app.core.security import hash_password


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