from pydantic import BaseModel, EmailStr, Field


class CompanyOwnerRegister(BaseModel):
    company_name: str = Field(min_length=2, max_length=150)
    company_email: EmailStr

    name: str = Field(min_length=2, max_length=150)
    email: EmailStr

    password: str = Field(min_length=8, max_length=128)