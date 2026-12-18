from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

# Synthetic @demo.local addresses are valid for this offline MVP but rejected by EmailStr.
LOCAL_EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class LoginRequest(BaseModel):
    email: str = Field(pattern=LOCAL_EMAIL, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class AuthenticatedUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: str
    role: str
    organization_id: UUID


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: AuthenticatedUser

