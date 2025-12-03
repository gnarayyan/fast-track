"""Authentication schemas"""

from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    """JWT token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    """Data stored in JWT token"""
    user_id: int
    email: str
    role: str


class UserLogin(BaseModel):
    """User login credentials"""
    username: EmailStr  # OAuth2 expects 'username' field
    password: str
