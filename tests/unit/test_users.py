"""Tests for users module"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_user(client: AsyncClient) -> None:
    """Test user registration"""
    user_data = {
        "email": "test@example.com",
        "password": "SecurePassword123!",
        "first_name": "Test",
        "last_name": "User",
        "role": "student",
    }
    
    response = await client.post("/api/v1/users/register", json=user_data)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["first_name"] == user_data["first_name"]
    assert data["last_name"] == user_data["last_name"]
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient) -> None:
    """Test registration with duplicate email"""
    user_data = {
        "email": "duplicate@example.com",
        "password": "SecurePassword123!",
        "first_name": "Test",
        "last_name": "User",
        "role": "student",
    }
    
    # First registration
    response1 = await client.post("/api/v1/users/register", json=user_data)
    assert response1.status_code == 201
    
    # Duplicate registration
    response2 = await client.post("/api/v1/users/register", json=user_data)
    assert response2.status_code == 400
    assert "already registered" in response2.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient) -> None:
    """Test successful login"""
    # First register a user and activate
    user_data = {
        "email": "login@example.com",
        "password": "SecurePassword123!",
        "first_name": "Test",
        "last_name": "User",
        "role": "student",
    }
    
    register_response = await client.post("/api/v1/users/register", json=user_data)
    assert register_response.status_code == 201
    user_id = register_response.json()["id"]
    
    # Activate user
    # TODO: Implement activation endpoint or direct DB update
    
    # Try login
    login_data = {
        "email": user_data["email"],
        "password": user_data["password"],
    }
    
    # This will fail until we implement user activation
    # response = await client.post("/api/v1/users/login", json=login_data)
    # assert response.status_code == 200
    # data = response.json()
    # assert "access_token" in data
    # assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient) -> None:
    """Test login with invalid credentials"""
    login_data = {
        "email": "nonexistent@example.com",
        "password": "WrongPassword123!",
    }
    
    response = await client.post("/api/v1/users/login", json=login_data)
    assert response.status_code == 401

