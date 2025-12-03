"""Test user endpoints"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_user_as_admin(client: AsyncClient, db_session):
    """Test creating user as admin"""
    # First create admin user
    from app.models.user import User
    from app.core.security import get_password_hash
    
    admin = User(
        email="admin@example.com",
        hashed_password=get_password_hash("adminpass"),
        full_name="Admin User",
        role="ADMIN",
        is_active=True
    )
    db_session.add(admin)
    await db_session.commit()
    
    # Login as admin
    login_response = await client.post(
        "/api/v1/auth/token",
        data={"username": "admin@example.com", "password": "adminpass"}
    )
    token = login_response.json()["access_token"]
    
    # Create new user
    response = await client.post(
        "/api/v1/users",
        json={
            "email": "newuser@example.com",
            "password": "newpassword",
            "full_name": "New User",
            "role": "DRIVER"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["role"] == "DRIVER"


@pytest.mark.asyncio
async def test_create_user_duplicate_email(client: AsyncClient, auth_token, test_user, db_session):
    """Test creating user with duplicate email"""
    # Upgrade test_user to admin
    test_user.role = "ADMIN"
    await db_session.commit()
    
    # Try to create user with existing email
    response = await client.post(
        "/api/v1/users",
        json={
            "email": test_user.email,
            "password": "somepass",
            "full_name": "Duplicate",
            "role": "DRIVER"
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]
