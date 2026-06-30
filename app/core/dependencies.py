from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.jwt import decode_access_token
from app.models.user import User

# Configure OAuth2 scheme. It looks for a 'Bearer <token>' in the Authorization header.
# OpenAPI (Swagger docs) will use tokenUrl to authenticate requests.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


def get_current_user(
    db: Session = Depends(get_db), 
    token: str = Depends(oauth2_scheme)
) -> User:
    """
    Dependency to get the currently authenticated user from the JWT token.
    Raises HTTP 401 Unauthorized if the token is invalid, expired, or user is not found.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # 1. Decode and verify the token
    email = decode_access_token(token)
    if email is None:
        raise credentials_exception
        
    # 2. Fetch the user from the MySQL database
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
        
    # 3. Return the authenticated user object
    return user


def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency to verify that the currently logged-in user is an admin.
    Raises HTTP 403 Forbidden if the user's role is not 'admin'.
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required."
        )
    return current_user
