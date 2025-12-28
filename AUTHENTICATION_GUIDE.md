# Step-by-Step Guide: Adding Authentication to Presenton

This guide will walk you through adding complete authentication features including signup, login, and JWT token management to your Presenton application.

## Project Overview
- **Backend**: FastAPI (Python) with SQLModel/SQLAlchemy
- **Frontend**: Next.js (TypeScript/React)
- **Database**: SQLite (async)

---

## Part 1: Backend Implementation (FastAPI)

### Step 1: Install Required Dependencies

Add the following packages to your FastAPI backend:

```bash
cd servers/fastapi
```

Add these dependencies to `pyproject.toml`:

```toml
dependencies = [
    # ... existing dependencies ...
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "python-multipart>=0.0.6",
]
```

Then install:
```bash
uv sync
```

### Step 2: Create User SQLModel

**File**: `servers/fastapi/models/sql/user.py`

Replace the existing content with:

```python
from datetime import datetime
from typing import Optional
import uuid
from sqlalchemy import Column, DateTime, String
from sqlmodel import Field, SQLModel

from utils.datetime_utils import get_current_utc_datetime


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    email: str = Field(unique=True, index=True, sa_column=Column(String, unique=True, index=True))
    hashed_password: str = Field(sa_column=Column(String))
    phone_number: Optional[str] = Field(default=None, sa_column=Column(String))
    is_active: bool = Field(default=True)
    created_at: datetime = Field(
        sa_column=Column(
            DateTime(timezone=True), nullable=False, default=get_current_utc_datetime
        ),
    )
    updated_at: datetime = Field(
        sa_column=Column(
            DateTime(timezone=True),
            nullable=False,
            default=get_current_utc_datetime,
            onupdate=get_current_utc_datetime,
        ),
    )
```

### Step 3: Create Password Hashing Utilities

**File**: `servers/fastapi/utils/password.py` (new file)

```python
from passlib.context import CryptContext

# Create password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)
```

### Step 4: Create JWT Utilities

**File**: `servers/fastapi/utils/jwt.py` (new file)

```python
import os
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt

# JWT Configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production-min-32-chars")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

**Note**: Make sure to set `JWT_SECRET_KEY` in your environment variables. Use a strong, random secret key in production (minimum 32 characters).

### Step 5: Create Authentication Schemas

**File**: `servers/fastapi/api/v1/users/schemas.py`

Replace the existing content with:

```python
from pydantic import BaseModel, EmailStr, constr
from typing import Optional
from uuid import UUID


class UserSignupRequest(BaseModel):
    email: EmailStr
    password: str
    phone_number: Optional[constr(min_length=10, max_length=15)] = None


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    phone_number: Optional[str] = None
    is_active: bool
    created_at: str
```

### Step 6: Create Authentication Router

**File**: `servers/fastapi/api/v1/users/router.py` (new file)

```python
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
```

### Step 7: Create Authentication Dependency

**File**: `servers/fastapi/api/v1/users/dependencies.py` (new file)

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from models.sql.user import User
from services.database import get_async_session
from utils.jwt import verify_token

security = HTTPBearer()


async def get_current_user_dependency(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    sql_session: AsyncSession = Depends(get_async_session),
) -> User:
    """Dependency to get the current authenticated user."""
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id: str = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from database
    result = await sql_session.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    return user
```

**Note**: The import for `get_current_user_dependency` is already included in the router.py file above. If you encounter circular import issues, you can move the dependency definition to a separate file and import it as shown.

### Step 8: Update Database Setup

**File**: `servers/fastapi/services/database.py`

Add User to the imports and table creation:

```python
# Add to imports
from models.sql.user import User

# Update create_db_and_tables function
async def create_db_and_tables():
    async with sql_engine.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: SQLModel.metadata.create_all(
                sync_conn,
                tables=[
                    User.__table__,  # Add this line
                    PresentationModel.__table__,
                    # ... rest of tables ...
                ],
            )
        )
    # ... rest of function ...
```

### Step 9: Register Authentication Router

**File**: `servers/fastapi/api/main.py`

Add the users router:

```python
from api.v1.users.router import API_V1_USERS_ROUTER

# Add to routers section
app.include_router(API_V1_USERS_ROUTER)
```

### Step 10: Update Environment Variables

Add to your `.env` file or environment:

```
JWT_SECRET_KEY=your-super-secret-key-minimum-32-characters-long-change-in-production
```

---

## Part 2: Frontend Implementation (Next.js)

### Step 11: Create Authentication API Service

**File**: `servers/nextjs/app/(presentation-generator)/services/api/auth.ts` (new file)

```typescript
import { getHeader } from "./header";
import { ApiResponseHandler } from "./api-error-handler";

export interface SignupRequest {
  email: string;
  password: string;
  phone_number?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  email: string;
}

export interface UserResponse {
  id: string;
  email: string;
  phone_number?: string;
  is_active: boolean;
  created_at: string;
}

export class AuthApi {
  static async signup(data: SignupRequest): Promise<TokenResponse> {
    try {
      const response = await fetch("/api/v1/users/signup", {
        method: "POST",
        headers: getHeader(),
        body: JSON.stringify(data),
      });
      return await ApiResponseHandler.handleResponse(
        response,
        "Failed to sign up"
      ) as TokenResponse;
    } catch (error) {
      console.error("Signup error:", error);
      throw error;
    }
  }

  static async login(data: LoginRequest): Promise<TokenResponse> {
    try {
      const response = await fetch("/api/v1/users/login", {
        method: "POST",
        headers: getHeader(),
        body: JSON.stringify(data),
      });
      return await ApiResponseHandler.handleResponse(
        response,
        "Failed to login"
      ) as TokenResponse;
    } catch (error) {
      console.error("Login error:", error);
      throw error;
    }
  }

  static async getCurrentUser(): Promise<UserResponse> {
    try {
      const token = AuthApi.getToken();
      const response = await fetch("/api/v1/users/me", {
        method: "GET",
        headers: {
          ...getHeader(),
          Authorization: `Bearer ${token}`,
        },
      });
      return await ApiResponseHandler.handleResponse(
        response,
        "Failed to get user"
      ) as UserResponse;
    } catch (error) {
      console.error("Get user error:", error);
      throw error;
    }
  }

  static setToken(token: string): void {
    if (typeof window !== "undefined") {
      localStorage.setItem("auth_token", token);
    }
  }

  static getToken(): string | null {
    if (typeof window !== "undefined") {
      return localStorage.getItem("auth_token");
    }
    return null;
  }

  static removeToken(): void {
    if (typeof window !== "undefined") {
      localStorage.removeItem("auth_token");
    }
  }

  static isAuthenticated(): boolean {
    return AuthApi.getToken() !== null;
  }
}
```

### Step 12: Update Header Utility to Include Auth Token

**File**: `servers/nextjs/app/(presentation-generator)/services/api/header.ts`

Update to include auth token:

```typescript
import { AuthApi } from "./auth";

export const getHeader = () => {
  const token = AuthApi.getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    Accept: "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  return headers;
};

export const getHeaderForFormData = () => {
  const token = AuthApi.getToken();
  const headers: Record<string, string> = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  return headers;
};
```

### Step 13: Create Authentication Context/Store

**File**: `servers/nextjs/store/slices/auth.ts` (new file)

```typescript
import { createSlice, createAsyncThunk, PayloadAction } from "@reduxjs/toolkit";
import { AuthApi, UserResponse, LoginRequest, SignupRequest } from "@/app/(presentation-generator)/services/api/auth";

interface AuthState {
  user: UserResponse | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

const initialState: AuthState = {
  user: null,
  token: AuthApi.getToken(),
  isAuthenticated: AuthApi.isAuthenticated(),
  isLoading: false,
  error: null,
};

// Async thunks
export const loginUser = createAsyncThunk(
  "auth/login",
  async (credentials: LoginRequest, { rejectWithValue }) => {
    try {
      const response = await AuthApi.login(credentials);
      AuthApi.setToken(response.access_token);
      const user = await AuthApi.getCurrentUser();
      return { token: response.access_token, user };
    } catch (error: any) {
      return rejectWithValue(error.message || "Login failed");
    }
  }
);

export const signupUser = createAsyncThunk(
  "auth/signup",
  async (userData: SignupRequest, { rejectWithValue }) => {
    try {
      const response = await AuthApi.signup(userData);
      AuthApi.setToken(response.access_token);
      const user = await AuthApi.getCurrentUser();
      return { token: response.access_token, user };
    } catch (error: any) {
      return rejectWithValue(error.message || "Signup failed");
    }
  }
);

export const getCurrentUser = createAsyncThunk(
  "auth/getCurrentUser",
  async (_, { rejectWithValue }) => {
    try {
      const user = await AuthApi.getCurrentUser();
      return user;
    } catch (error: any) {
      return rejectWithValue(error.message || "Failed to get user");
    }
  }
);

const authSlice = createSlice({
  name: "auth",
  initialState,
  reducers: {
    logout: (state) => {
      AuthApi.removeToken();
      state.user = null;
      state.token = null;
      state.isAuthenticated = false;
      state.error = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    // Login
    builder
      .addCase(loginUser.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(loginUser.fulfilled, (state, action) => {
        state.isLoading = false;
        state.isAuthenticated = true;
        state.token = action.payload.token;
        state.user = action.payload.user;
        state.error = null;
      })
      .addCase(loginUser.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Signup
    builder
      .addCase(signupUser.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(signupUser.fulfilled, (state, action) => {
        state.isLoading = false;
        state.isAuthenticated = true;
        state.token = action.payload.token;
        state.user = action.payload.user;
        state.error = null;
      })
      .addCase(signupUser.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Get current user
    builder
      .addCase(getCurrentUser.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(getCurrentUser.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload;
        state.isAuthenticated = true;
      })
      .addCase(getCurrentUser.rejected, (state) => {
        state.isLoading = false;
        state.isAuthenticated = false;
        state.user = null;
        AuthApi.removeToken();
      });
  },
});

export const { logout, clearError } = authSlice.actions;
export default authSlice.reducer;
```

### Step 14: Update Redux Store

**File**: `servers/nextjs/store/store.ts`

Add auth reducer:

```typescript
// Add import
import authReducer from "./slices/auth";

// Add to store configuration
export const store = configureStore({
  reducer: {
    // ... existing reducers ...
    auth: authReducer,
  },
});
```

### Step 15: Create Login Page

**File**: `servers/nextjs/app/(auth)/login/page.tsx` (new file)

```typescript
"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useDispatch, useSelector } from "react-redux";
import { loginUser, clearError } from "@/store/slices/auth";
import { AppDispatch, RootState } from "@/store/store";
import { toast } from "sonner";
import Link from "next/link";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const router = useRouter();
  const dispatch = useDispatch<AppDispatch>();
  const { isLoading, error } = useSelector((state: RootState) => state.auth);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    dispatch(clearError());

    try {
      await dispatch(loginUser({ email, password })).unwrap();
      toast.success("Login successful!");
      router.push("/dashboard");
    } catch (error: any) {
      toast.error(error || "Login failed");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full space-y-8 p-8 bg-white rounded-lg shadow-md">
        <h2 className="text-3xl font-bold text-center">Login</h2>
        <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
          <div>
            <label htmlFor="email" className="block text-sm font-medium text-gray-700">
              Email
            </label>
            <input
              id="email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            />
          </div>
          <div>
            <label htmlFor="password" className="block text-sm font-medium text-gray-700">
              Password
            </label>
            <input
              id="password"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            />
          </div>
          {error && (
            <div className="text-red-600 text-sm">{error}</div>
          )}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
          >
            {isLoading ? "Logging in..." : "Login"}
          </button>
          <div className="text-center">
            <Link href="/signup" className="text-indigo-600 hover:text-indigo-500">
              Don't have an account? Sign up
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
}
```

### Step 16: Create Signup Page

**File**: `servers/nextjs/app/(auth)/signup/page.tsx` (new file)

```typescript
"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useDispatch, useSelector } from "react-redux";
import { signupUser, clearError } from "@/store/slices/auth";
import { AppDispatch, RootState } from "@/store/store";
import { toast } from "sonner";
import Link from "next/link";

export default function SignupPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const router = useRouter();
  const dispatch = useDispatch<AppDispatch>();
  const { isLoading, error } = useSelector((state: RootState) => state.auth);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    dispatch(clearError());

    try {
      await dispatch(signupUser({ 
        email, 
        password, 
        phone_number: phoneNumber || undefined 
      })).unwrap();
      toast.success("Signup successful!");
      router.push("/dashboard");
    } catch (error: any) {
      toast.error(error || "Signup failed");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full space-y-8 p-8 bg-white rounded-lg shadow-md">
        <h2 className="text-3xl font-bold text-center">Sign Up</h2>
        <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
          <div>
            <label htmlFor="email" className="block text-sm font-medium text-gray-700">
              Email
            </label>
            <input
              id="email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            />
          </div>
          <div>
            <label htmlFor="password" className="block text-sm font-medium text-gray-700">
              Password
            </label>
            <input
              id="password"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            />
          </div>
          <div>
            <label htmlFor="phone" className="block text-sm font-medium text-gray-700">
              Phone Number (Optional)
            </label>
            <input
              id="phone"
              type="tel"
              value={phoneNumber}
              onChange={(e) => setPhoneNumber(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            />
          </div>
          {error && (
            <div className="text-red-600 text-sm">{error}</div>
          )}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
          >
            {isLoading ? "Signing up..." : "Sign Up"}
          </button>
          <div className="text-center">
            <Link href="/login" className="text-indigo-600 hover:text-indigo-500">
              Already have an account? Login
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
}
```

### Step 17: Create Protected Route Component

**File**: `servers/nextjs/components/ProtectedRoute.tsx` (new file)

```typescript
"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useSelector, useDispatch } from "react-redux";
import { RootState, AppDispatch } from "@/store/store";
import { getCurrentUser } from "@/store/slices/auth";

export default function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const dispatch = useDispatch<AppDispatch>();
  const { isAuthenticated, isLoading, token } = useSelector((state: RootState) => state.auth);

  useEffect(() => {
    if (token && !isAuthenticated) {
      dispatch(getCurrentUser());
    } else if (!token && !isLoading) {
      router.push("/login");
    }
  }, [token, isAuthenticated, isLoading, dispatch, router]);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-lg">Loading...</div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  return <>{children}</>;
}
```

### Step 18: Update Next.js Config for API Rewrites

**File**: `servers/nextjs/next.config.mjs`

Add rewrite for API calls (if not already configured):

```javascript
async rewrites() {
  return [
    {
      source: '/app_data/fonts/:path*',
      destination: 'http://localhost:8000/app_data/fonts/:path*',
    },
    {
      source: '/api/v1/:path*',
      destination: 'http://localhost:8000/api/v1/:path*',
    },
  ];
},
```

### Step 19: Protect Routes (Optional)

To protect specific routes, wrap them with `ProtectedRoute`:

**Example**: `servers/nextjs/app/(presentation-generator)/dashboard/page.tsx`

```typescript
import ProtectedRoute from "@/components/ProtectedRoute";

export default function DashboardPage() {
  return (
    <ProtectedRoute>
      {/* Your existing dashboard content */}
    </ProtectedRoute>
  );
}
```

### Step 20: Add Logout Functionality

Add a logout button in your header/navigation:

```typescript
import { useDispatch } from "react-redux";
import { logout } from "@/store/slices/auth";
import { useRouter } from "next/navigation";

// In your component
const dispatch = useDispatch();
const router = useRouter();

const handleLogout = () => {
  dispatch(logout());
  router.push("/login");
};
```

---

## Testing the Implementation

1. **Start the backend**:
   ```bash
   cd servers/fastapi
   uvicorn server:app --reload
   ```

2. **Start the frontend**:
   ```bash
   cd servers/nextjs
   npm run dev
   ```

3. **Test Signup**:
   - Navigate to `/signup`
   - Fill in email, password, and optional phone number
   - Submit and verify token is stored

4. **Test Login**:
   - Navigate to `/login`
   - Use the credentials you just created
   - Verify you're redirected to dashboard

5. **Test Protected Routes**:
   - Try accessing protected routes without login
   - Verify you're redirected to login page

6. **Test API Calls**:
   - Verify API calls include the Authorization header
   - Check backend logs for token validation

---

## Additional Considerations

1. **Token Refresh**: Implement token refresh mechanism for long sessions
2. **Password Reset**: Add password reset functionality
3. **Email Verification**: Add email verification on signup
4. **Rate Limiting**: Add rate limiting to login/signup endpoints
5. **CORS**: Ensure CORS is properly configured for your frontend domain
6. **Environment Variables**: Use secure environment variables for JWT_SECRET_KEY in production

---

## Summary

You've now implemented:
- ✅ User model with password hashing
- ✅ JWT token generation and validation
- ✅ Signup endpoint
- ✅ Login endpoint
- ✅ Protected routes middleware
- ✅ Frontend authentication pages
- ✅ Token storage and management
- ✅ Redux state management for auth

The authentication system is now fully functional!
