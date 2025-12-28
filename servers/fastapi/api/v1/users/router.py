from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from models.sql.user import User
from api.v1.users.schemas import (
    UserSignupRequest,
    UserLoginRequest,
    TokenResponse,
    UserResponse,
)
from api.v1.users.dependencies import get_current_user_dependency
from services.database import get_async_session
from utils.password import verify_password, get_password_hash
from utils.jwt import create_access_token

API_V1_USERS_ROUTER = APIRouter(prefix="/api/v1/users", tags=["Users"])


@API_V1_USERS_ROUTER.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    user_data: UserSignupRequest,
    sql_session: AsyncSession = Depends(get_async_session),
):
    """Register a new user."""
    try:
        # Check if user already exists
        result = await sql_session.execute(
            select(User).where(User.email == user_data.email)
        )
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        
        # Create new user
        hashed_password = get_password_hash(user_data.password)
        new_user = User(
            email=user_data.email,
            hashed_password=hashed_password,
            phone_number=user_data.phone_number,
        )
        
        sql_session.add(new_user)
        await sql_session.commit()
        await sql_session.refresh(new_user)
        
        # Create access token
        access_token = create_access_token(data={"sub": str(new_user.id), "email": new_user.email})
        
        return TokenResponse(
            access_token=access_token,
            user_id=str(new_user.id),
            email=new_user.email,
        )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"Error during signup: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)  # Print to server logs
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@API_V1_USERS_ROUTER.post("/login", response_model=TokenResponse)
async def login(
    user_data: UserLoginRequest,
    sql_session: AsyncSession = Depends(get_async_session),
):
    """Authenticate user and return JWT token."""
    # Find user by email
    result = await sql_session.execute(
        select(User).where(User.email == user_data.email)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    
    # Verify password
    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
    
    return TokenResponse(
        access_token=access_token,
        user_id=str(user.id),
        email=user.email,
    )


@API_V1_USERS_ROUTER.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user: User = Depends(get_current_user_dependency),
):
    """Get current authenticated user."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        phone_number=current_user.phone_number,
        is_active=current_user.is_active,
        created_at=current_user.created_at.isoformat(),
    )

