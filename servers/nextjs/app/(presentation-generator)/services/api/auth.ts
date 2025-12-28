import { getHeader } from "./header";
import { ApiResponseHandler } from "./api-error-handler";

export interface SignupRequest {
  email: string;
  password: string;
  phone_number: string;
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

