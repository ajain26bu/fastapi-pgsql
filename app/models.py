from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime

# Request Models
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    age: int = Field(..., gt=0, lt=150, description="User's age")

    @validator('email')
    def validate_email(cls, value):
        allowed_domains = ['example.com', 'test.com', 'sample.org']
        domain = value.split('@')[1]
        if domain not in allowed_domains:
            raise ValueError(f'Email must be from one of the following domains: {", ".join(allowed_domains)}')
        return value

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="User's full name")
    email: Optional[EmailStr] = Field(None, description="User's email address")
    age: Optional[int] = Field(None, gt=0, lt=150, description="User's age")

# Response Models
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int
    created_at: datetime
    updated_at: datetime
    is_active: bool

    class Config:
        from_attributes = True

class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int
    page: int
    size: int

# Project Models (for advanced practice)
class ProjectCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    owner_id: int

class ProjectResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    owner_id: int
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True

class ProjectUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None