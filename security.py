from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
from uuid import UUID
import jwt
import os
from dotenv import load_dotenv

load_dotenv()

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)

def generate_jwt(user: UUID) -> str:
    expiration_date_time = datetime.now(timezone.utc) + timedelta(minutes=30)

    payload = {
        "sub":str(user),
        "exp": expiration_date_time
    }

    return jwt.encode(payload, os.getenv("APP_SECRET_KEY"), algorithm="HS256")

def decode_token(token: str):
    try:
        return jwt.decode(
            token,
            os.getenv("APP_SECRET_KEY"),
            algorithms=["HS256"]
        )
    except jwt.ExpiredSignatureError:
        return {"error": "Token expired"}
    except jwt.InvalidTokenError as e:
        return {"error": str(e)}