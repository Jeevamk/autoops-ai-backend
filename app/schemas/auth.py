from pydantic import BaseModel, EmailStr, Field


class CompanyOwnerRegister(BaseModel):
    company_name: str = Field(min_length=2, max_length=150)
    company_email: EmailStr
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# Login request
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


# Login response
class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    name: str
    email: EmailStr
    company_id: str
    role: str