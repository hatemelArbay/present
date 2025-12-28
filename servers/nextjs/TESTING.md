# Frontend Authentication Testing Guide

## Quick Start

### 1. Start Backend (FastAPI)
```powershell
cd servers\fastapi
$env:APP_DATA_DIRECTORY="..\..\app_data"
python server.py --port 8000 --reload false
```

### 2. Start Frontend (Next.js)
```powershell
cd servers\nextjs
npm run dev
```

The frontend will run on `http://localhost:3000` (or the next available port)

## Testing Steps

### Test 1: Signup Flow
1. Open browser to `http://localhost:3000/signup`
2. Fill in:
   - Email: `test@example.com`
   - Password: `testpassword123`
   - Phone (optional): `1234567890`
3. Click "Sign Up"
4. **Expected Results:**
   - ✅ Success toast: "Signup successful!"
   - ✅ Redirect to `/dashboard`
   - ✅ User email visible in header dropdown
   - ✅ Token stored in localStorage (check DevTools > Application > Local Storage)

### Test 2: Login Flow
1. Navigate to `http://localhost:3000/login`
2. Fill in:
   - Email: `test@example.com`
   - Password: `testpassword123`
3. Click "Login"
4. **Expected Results:**
   - ✅ Success toast: "Login successful!"
   - ✅ Redirect to `/dashboard`
   - ✅ User email visible in header dropdown

### Test 3: Protected Routes
1. While logged in, navigate to `/dashboard`
2. **Expected:** Should access without redirect
3. Click logout in header dropdown
4. Try to access `/dashboard` again
5. **Expected:** Should redirect to `/login`

### Test 4: Token Persistence
1. Login successfully
2. Refresh the page (F5)
3. **Expected:** Should remain logged in (token persists)

### Test 5: Error Handling
1. Try login with wrong password
2. **Expected:** Error message displayed
3. Try signup with existing email
4. **Expected:** Error message displayed

### Test 6: Logout
1. Click on user email in header
2. Click "Logout"
3. **Expected:**
   - ✅ Success toast: "Logged out successfully"
   - ✅ Redirect to `/login`
   - ✅ Token removed from localStorage

## Browser DevTools Checks

### Network Tab
- Open DevTools (F12) > Network tab
- Look for requests to `/api/v1/users/*`
- Check:
  - ✅ Signup: POST `/api/v1/users/signup` → 200 OK
  - ✅ Login: POST `/api/v1/users/login` → 200 OK
  - ✅ Get User: GET `/api/v1/users/me` → 200 OK (with Authorization header)

### Application Tab
- DevTools > Application > Local Storage > `http://localhost:3000`
- Check for `auth_token` key
- Token should be a long JWT string

### Console Tab
- Check for any errors
- Should see no authentication-related errors

## API Endpoints Being Tested

1. **POST** `/api/v1/users/signup`
   - Body: `{ email, password, phone_number? }`
   - Response: `{ access_token, token_type, user_id, email }`

2. **POST** `/api/v1/users/login`
   - Body: `{ email, password }`
   - Response: `{ access_token, token_type, user_id, email }`

3. **GET** `/api/v1/users/me`
   - Headers: `Authorization: Bearer <token>`
   - Response: `{ id, email, phone_number?, is_active, created_at }`

## Troubleshooting

### Issue: CORS Errors
- **Solution:** Ensure backend CORS is configured for `http://localhost:3000`
- Check `servers/fastapi/api/main.py` for CORS middleware

### Issue: 404 on API calls
- **Solution:** 
  - Check Next.js rewrites in `next.config.mjs`
  - Ensure backend is running on port 8000
  - Check browser Network tab for actual request URL

### Issue: Token not persisting
- **Solution:**
  - Check browser localStorage is enabled
  - Check `AuthApi.setToken()` is being called
  - Verify token in DevTools > Application > Local Storage

### Issue: Redirect loop
- **Solution:**
  - Check `AuthInitializer.tsx` public routes list
  - Ensure `/login` and `/signup` are in public routes
  - Check token validation logic

## Manual API Testing

You can also test the backend directly using the HTML test file:

1. Open `servers/nextjs/test-auth.html` in browser
2. Make sure backend is running on `http://localhost:8000`
3. Test each endpoint using the buttons

## Expected Console Output

When testing, you should see in the browser console:
- No authentication errors
- Successful API calls logged
- Token stored/retrieved messages (if logging is enabled)

