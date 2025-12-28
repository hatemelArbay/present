import bcrypt
from passlib.context import CryptContext

# Create password context with explicit backend to avoid initialization issues
# Use bcrypt directly to avoid passlib's internal detection issues
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__ident="2b")

# Bcrypt has a 72-byte limit for passwords
MAX_PASSWORD_BYTES = 72


def _truncate_to_bytes(password: str, max_bytes: int = MAX_PASSWORD_BYTES) -> bytes:
    """Truncate password to max_bytes, ensuring valid UTF-8."""
    password_bytes = password.encode('utf-8')
    if len(password_bytes) <= max_bytes:
        return password_bytes
    
    # Truncate to max_bytes
    truncated = password_bytes[:max_bytes]
    # Remove any incomplete UTF-8 sequences at the end
    while truncated and (truncated[-1] & 0x80) and not (truncated[-1] & 0xC0 == 0xC0):
        truncated = truncated[:-1]
    return truncated


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    # Truncate password to 72 bytes if needed (bcrypt limitation)
    password_bytes = _truncate_to_bytes(plain_password)
    # Use bcrypt directly to avoid passlib issues
    try:
        return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))
    except Exception:
        # Fallback to passlib if bcrypt direct fails
        truncated_password = password_bytes.decode('utf-8', errors='ignore')
        return pwd_context.verify(truncated_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password. Bcrypt has a 72-byte limit, so we truncate if necessary."""
    # Truncate password to 72 bytes if needed (bcrypt limitation)
    password_bytes = _truncate_to_bytes(password)
    # Use bcrypt directly to avoid passlib initialization issues
    try:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    except Exception:
        # Fallback to passlib if bcrypt direct fails
        truncated_password = password_bytes.decode('utf-8', errors='ignore')
        return pwd_context.hash(truncated_password)

