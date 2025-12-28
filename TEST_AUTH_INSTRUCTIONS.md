# Testing Authentication Endpoints

## Step 1: Start the FastAPI Server

Open a **new terminal/PowerShell window** and run:

```powershell
cd servers\fastapi
$env:APP_DATA_DIRECTORY="..\..\app_data"
python server.py --port 8000 --reload false
```

Wait until you see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

## Step 2: Run the Test Script

In a **different terminal/PowerShell window**, run:

```powershell
cd servers\fastapi
python test_auth.py
```

## Step 3: Manual Testing with curl (Alternative)

If you prefer to test manually, you can use these curl commands:

### 1. Signup
```powershell
curl -X POST http://localhost:8000/api/v1/users/signup `
  -H "Content-Type: application/json" `
  -d '{\"email\": \"test@example.com\", \"password\": \"test123\", \"phone_number\": \"1234567890\"}'
```

### 2. Login
```powershell
curl -X POST http://localhost:8000/api/v1/users/login `
  -H "Content-Type: application/json" `
  -d '{\"email\": \"test@example.com\", \"password\": \"test123\"}'
```

### 3. Get Current User (Protected - requires token)
```powershell
# Replace YOUR_TOKEN with the access_token from login/signup response
curl -X GET http://localhost:8000/api/v1/users/me `
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Expected Results

### Signup Response (201 Created):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_id": "uuid-here",
  "email": "test@example.com"
}
```

### Login Response (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_id": "uuid-here",
  "email": "test@example.com"
}
```

### Get Current User Response (200 OK):
```json
{
  "id": "uuid-here",
  "email": "test@example.com",
  "phone_number": "1234567890",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

## Troubleshooting

1. **Server won't start**: Make sure you're in the `servers/fastapi` directory and all dependencies are installed
2. **Connection refused**: Ensure the server is running on port 8000
3. **401 Unauthorized**: Make sure you're including the `Authorization: Bearer <token>` header for protected endpoints
4. **Database errors**: The User table will be created automatically on first server start

