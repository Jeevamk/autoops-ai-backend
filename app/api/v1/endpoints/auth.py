from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.schemas.auth import CompanyOwnerRegister
from app.services.auth_service import register_company_owner


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    data: CompanyOwnerRegister,
    db: Session = Depends(get_db)
):
    try:
        company, user = register_company_owner(db, data)

        return {
            "message": "Company registered successfully",
            "company": {
                "id": str(company.id),
                "name": company.name,
                "email": company.email
            },
            "user": {
                "id": str(user.id),
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Company or user email already registered"
        )