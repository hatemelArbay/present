# Docker Setup with Authentication

This guide explains how to run Presenton with authentication features using Docker.

## Prerequisites

- Docker and Docker Compose installed
- A `.env` file in the project root (or environment variables set)

## Environment Variables

### Required for Authentication

Add the following environment variable to your `.env` file or Docker Compose environment:

```bash
JWT_SECRET_KEY=your-secret-key-minimum-32-characters-long-change-in-production
```

**Important:** Generate a secure random key for production. You can generate one using:

```bash
# Linux/Mac
openssl rand -hex 32

# Windows PowerShell
-join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})
```

### Example `.env` File

Create a `.env` file in the project root with all required variables:

```bash
# Authentication
JWT_SECRET_KEY=IMzGurxTzaM21sLetEG11ArOsYeWLQQUjsEBS5mRzNA

# AI Model Configuration
LLM=openai
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4

# Database (optional, defaults to SQLite)
DATABASE_URL=sqlite+aiosqlite:///./container.db

# Other configurations...
CAN_CHANGE_KEYS=true
PEXELS_API_KEY=your-pexels-key
```

## Running with Docker

### Development Mode (with hot reload)

```bash
# Build and run development container
docker-compose up development

# Or with GPU support
docker-compose up development-gpu
```

### Production Mode

```bash
# Build and run production container
docker-compose up production

# Or with GPU support
docker-compose up production-gpu
```

### Building the Image

```bash
# Build production image
docker-compose build production

# Build development image
docker-compose build development
```

## Accessing the Application

Once the container is running:

- **Application:** http://localhost:5000
- **API Documentation:** http://localhost:5000/docs
- **Login Page:** http://localhost:5000/login
- **Signup Page:** http://localhost:5000/signup

## Authentication Endpoints

The following authentication endpoints are available:

- `POST /api/v1/users/signup` - Register a new user
- `POST /api/v1/users/login` - Login and get JWT token
- `GET /api/v1/users/me` - Get current user (requires authentication)

## Protected Routes

All routes under `/dashboard`, `/upload`, `/settings`, and other presentation generator routes require authentication. Users will be redirected to `/login` if not authenticated.

## Database

The authentication system uses SQLite by default (stored in `container.db`). The database is automatically created when the container starts.

For production, you can use PostgreSQL or MySQL by setting the `DATABASE_URL` environment variable:

```bash
# PostgreSQL example
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname

# MySQL example
DATABASE_URL=mysql+aiomysql://user:password@host:3306/dbname
```

## Troubleshooting

### Authentication Not Working

1. **Check JWT_SECRET_KEY is set:**
   ```bash
   docker-compose exec production env | grep JWT_SECRET_KEY
   ```

2. **Check database is created:**
   ```bash
   docker-compose exec production ls -la /app/servers/fastapi/container.db
   ```

3. **View FastAPI logs:**
   ```bash
   docker-compose logs production | grep -i auth
   ```

### Dependencies Missing

If you see import errors for authentication packages, rebuild the Docker image:

```bash
docker-compose build --no-cache production
```

### Port Already in Use

If port 5000 is already in use, change it in `docker-compose.yml`:

```yaml
ports:
  - "5001:80"  # Change 5000 to 5001 or any available port
```

## Docker Services

The project includes four Docker services:

1. **production** - Production build without GPU
2. **production-gpu** - Production build with NVIDIA GPU support
3. **development** - Development build with hot reload (no GPU)
4. **development-gpu** - Development build with hot reload and GPU support

## Volumes

The following volumes are mounted:

- `./app_data:/app_data` - Application data (images, exports, fonts, etc.)
- `.:/app` - Application code (only in development mode)

## Stopping the Container

```bash
# Stop and remove containers
docker-compose down

# Stop, remove containers, and volumes
docker-compose down -v
```

## Updating Authentication Code

After making changes to authentication code:

1. **Development mode:** Changes are reflected immediately (hot reload)
2. **Production mode:** Rebuild the image:
   ```bash
   docker-compose build production
   docker-compose up production
   ```

## Security Notes

1. **Never commit `.env` files** - Add `.env` to `.gitignore`
2. **Use strong JWT_SECRET_KEY** - Minimum 32 characters, random
3. **Change default keys** - Don't use example keys in production
4. **Use HTTPS in production** - Configure reverse proxy (nginx/traefik) with SSL
5. **Database security** - Use strong passwords for production databases

## Profile Features

The application now includes a complete user profile system:

- **User Profile Page** (`/profile`) - View all your presentations
- **Presentation Management** - Edit, delete, or download your presentations
- **User Ownership** - All presentations are automatically linked to the authenticated user
- **Download Options** - Export presentations as PPTX or PDF

### Accessing Your Profile

1. Log in to the application
2. Click on your email in the header
3. Select "Profile" from the dropdown menu
4. View all your presentations with options to edit, download, or delete

## Database Migration

The database schema automatically updates when the container starts. The `user_id` field has been added to presentations table and is nullable for backward compatibility.

**Note:** If you have existing presentations in your database, they will have `user_id = NULL`. New presentations will automatically be linked to the authenticated user.

## Next Steps

1. Set up your `.env` file with required variables
2. Build and run the Docker container
3. Access the application at http://localhost:5000
4. Create your first user account via the signup page
5. Start generating presentations!
6. Access your profile to manage all your presentations

