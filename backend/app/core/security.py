from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional
from jose import jwt, JWTError
from app.core.config import settings
from app.db.database import get_db
from app.db.models import Profile

security = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_user_id: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Profile:
    """
    Authenticate user via Supabase JWT or development headers.
    Ensures user exists in the profiles database table.
    """
    user_id = None
    email = None
    role = "student"
    full_name = "Campus User"

    if credentials and credentials.credentials:
        token = credentials.credentials
        try:
            # Decode JWT payload (without signature verification if testing, or with secret)
            payload = jwt.decode(
                token,
                settings.JWT_SECRET,
                algorithms=[settings.ALGORITHM],
                options={"verify_signature": False}  # Supabase JWT signature
            )
            user_id = payload.get("sub")
            email = payload.get("email")
            user_metadata = payload.get("user_metadata", {})
            full_name = user_metadata.get("full_name", email.split("@")[0] if email else "User")
            role = user_metadata.get("role", "student")
        except JWTError:
            # If invalid token
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"},
            )
    elif x_user_id:
        # Development / test header
        user_id = x_user_id
        role = x_user_role or "student"
        email = f"{user_id}@college.edu"
        full_name = f"User {user_id}"
    else:
        # Fallback default dev profile if running in development mode
        if settings.ENVIRONMENT == "development":
            user_id = "00000000-0000-0000-0000-000000000001"
            email = "student@college.edu"
            full_name = "Demo Student"
            role = "student"
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
                headers={"WWW-Authenticate": "Bearer"},
            )

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Ensure profile exists in DB
    profile = db.query(Profile).filter(Profile.id == user_id).first()
    if not profile:
        profile = Profile(
            id=user_id,
            email=email or f"{user_id}@campus.edu",
            full_name=full_name or "Campus User",
            role=role or "student"
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)

    return profile

def require_admin(current_user: Profile = Depends(get_current_user)) -> Profile:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user
