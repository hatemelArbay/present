"use client";

import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { AppDispatch, RootState } from "@/store/store";
import { getCurrentUser } from "@/store/slices/auth";
import { usePathname, useRouter } from "next/navigation";

export function AuthInitializer({ children }: { children: React.ReactNode }) {
  const dispatch = useDispatch<AppDispatch>();
  const { token, isAuthenticated } = useSelector((state: RootState) => state.auth);
  const pathname = usePathname();
  const router = useRouter();

  // Public routes that don't require authentication
  const publicRoutes = ["/login", "/signup", "/"];
  
  // Check if current route is in the presentation-generator group (protected)
  const isProtectedRoute = pathname.startsWith("/dashboard") || 
                          pathname.startsWith("/upload") ||
                          pathname.startsWith("/outline") ||
                          pathname.startsWith("/presentation") ||
                          pathname.startsWith("/custom-template") ||
                          pathname.startsWith("/settings") ||
                          pathname.startsWith("/template-preview") ||
                          pathname.startsWith("/documents-preview") ||
                          pathname.startsWith("/pdf-maker");

  useEffect(() => {
    // If we have a token but no user data, try to fetch the current user
    if (token && !isAuthenticated) {
      dispatch(getCurrentUser());
    }
  }, [token, isAuthenticated, dispatch]);

  // Redirect to login if not authenticated and trying to access protected routes
  useEffect(() => {
    if (!token && !publicRoutes.includes(pathname) && isProtectedRoute) {
      // Only redirect if we're not already on a public route and it's a protected route
      router.push("/login");
    }
  }, [token, pathname, router, isProtectedRoute]);

  return <>{children}</>;
}

