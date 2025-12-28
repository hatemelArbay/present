# Frontend Authentication Testing Guide

## Prerequisites
1. **Backend must be running** on `http://localhost:8000`
   - Start it with: `cd servers/fastapi && python server.py --port 8000 --reload false`

2. **Frontend must be running** on `http://localhost:3000` (or configured port)
   - Start it with: `cd servers/nextjs && npm run dev`

## Testing Steps

### 1. Test Signup
1. Navigate to `http://localhost:3000/signup`
2. Fill in the form:
   - Email: `test@example.com`
   - Password: `testpassword123`
   - Phone (optional): `1234567890`
3. Click "Sign Up"
4. **Expected**: 
   - Success toast message
   - Redirect to `/dashboard`
   - User email shown in header dropdown

### 2. Test Login
1. Navigate to `http://localhost:3000/login`
2. Fill in the form:
   - Email: `test@example.com`
   - Password: `testpassword123`
3. Click "Login"
4. **Expected**:
   - Success toast message
   - Redirect to `/dashboard`
   - User email shown in header dropdown

### 3. Test Protected Routes
1. While logged in, navigate to `/dashboard`
2. **Expected**: Should access the page without redirect
3. Logout using the header dropdown
4. Try to access `/dashboard` again
5. **Expected**: Should redirect to `/login`

### 4. Test Logout
1. Click on user email in header
2. Click "Logout"
3. **Expected**:
   - Success toast message
   - Redirect to `/login`
   - Token removed from localStorage

### 5. Test Token Persistence
1. Login successfully
2. Refresh the page
3. **Expected**: Should remain logged in (token persists in localStorage)

### 6. Test Error Handling
1. Try to login with wrong password
2. **Expected**: Error message displayed
3. Try to signup with existing email
4. **Expected**: Error message displayed

## Browser Console Checks
- Open DevTools (F12)
- Check Network tab for API calls to `/api/v1/users/*`
- Check Application tab > Local Storage for `auth_token`
- Check for any console errors

## Common Issues

### CORS Errors
- Ensure backend has CORS configured for `http://localhost:3000`

### 404 on API calls
- Check Next.js rewrites in `next.config.mjs` are correct
- Ensure backend is running on port 8000

### Token not persisting
- Check browser localStorage is enabled
- Check `AuthApi.setToken()` is being called

