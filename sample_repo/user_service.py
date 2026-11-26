"""
User Service API - Sample E-Commerce Repository
Contains user registration, profile updates, and authentication checks.
"""
from typing import Dict, Optional, List
import re

class UserService:
    def __init__(self):
        self.users: Dict[str, Dict] = {}

    def register_user(self, payload: Dict) -> Dict:
        """
        Register a new user account.
        
        SMELL / OPPORTUNITY:
        1. No email regex validation (accepts 'invalid-email', empty string).
        2. No password strength / minimum length enforcement (accepts '1').
        3. No username uniqueness or sanitation.
        4. Does not return standard HTTP-style error dict / raise DomainValidationError.
        """
        username = payload.get("username")
        email = payload.get("email")
        password = payload.get("password")

        # Weak validation - only checks presence, not format or length!
        if not username or not email or not password:
            raise ValueError("Missing required fields")

        user_id = f"user_{len(self.users) + 1}"
        user_record = {
            "id": user_id,
            "username": username,
            "email": email,
            "password_hash": f"hash_{password}",  # Weak pseudo-hash
            "is_active": True,
            "role": payload.get("role", "customer")
        }
        self.users[user_id] = user_record
        return {"id": user_id, "username": username, "email": email, "role": user_record["role"]}

    def update_email(self, user_id: str, new_email: str) -> Dict:
        """Update existing user's email address."""
        if user_id not in self.users:
            raise KeyError(f"User {user_id} not found")
            
        # Missing validation: accepts unvalidated email
        self.users[user_id]["email"] = new_email
        return {"id": user_id, "email": new_email, "updated": True}

    def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        return self.users.get(user_id)
