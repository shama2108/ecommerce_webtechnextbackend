# pyrefly: ignore [missing-import]
import bcrypt


def hash_password(password: str) -> str:
    """
    Convert plain password into a secure hash.
    """
    # bcrypt expects bytes, so encode password, generate salt, hash, and decode back to string
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Compare a plain password with its hashed version.
    """
    # bcrypt.checkpw expects bytes for both arguments
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))