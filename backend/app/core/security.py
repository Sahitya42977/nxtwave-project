from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional
from app.core.config import settings
from app.db.database import get_db
from app.db.models import Profile

security = HTTPBearer(auto_error=False)

def sync_profile_role(
    db: Session,
    user_id: str,
    email: Optional[str] = None,
    full_name: Optional[str] = None,
    role: str = "student"
) -> Profile:
    """Ensure the local profile exists and stays synchronized with the authenticated role."""
    profile = db.query(Profile).filter(Profile.id == user_id).first()
    if not profile:
        profile = Profile(
            id=user_id,
            email=email or f"{user_id}@campus.edu",
            full_name=full_name or "Campus User",
            role=role or "student"
        )
        db.add(profile)
    else:
        profile.email = email or profile.email
        profile.full_name = full_name or profile.full_name
        if role in {"student", "admin"} and profile.role != role:
            profile.role = role

    db.commit()
    db.refresh(profile)
    return profile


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
    is_local_dev = settings.ENVIRONMENT.lower() in {"development", "testing"}

    if credentials and credentials.credentials:
        token = credentials.credentials
        try:
            from supabase import create_client
            if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
                raise ValueError("Supabase is not configured")
            user = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY).auth.get_user(token).user
            if not user:
                raise ValueError("No authenticated user")
            user_id = str(user.id)
            email = user.email
            full_name = (user.user_metadata or {}).get("full_name", email.split("@")[0] if email else "User")
            role = (user.user_metadata or {}).get("role", "student")
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"},
            )
    elif x_user_id and is_local_dev:
        user_id = x_user_id
        role = x_user_role or "student"
        email = f"{user_id}@college.edu"
        full_name = f"User {user_id}"
    else:
        if is_local_dev:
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

    return sync_profile_role(db, user_id, email, full_name, role)

def require_admin(current_user: Profile = Depends(get_current_user)) -> Profile:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user
