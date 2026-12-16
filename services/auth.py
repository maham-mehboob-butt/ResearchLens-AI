"""
Researcher Authentication & Account Management for ResearchLens AI.
Provides salted PBKDF2-HMAC-SHA256 password hashing and per-user workspace isolation.
"""

import hashlib
import hmac
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
USERS_FILE = PROJECT_ROOT / "workspace_data" / "users.json"


def _ensure_users_file() -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text(json.dumps({}, indent=2), encoding="utf-8")


def _load_users() -> dict[str, Any]:
    _ensure_users_file()
    try:
        return json.loads(USERS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_users(users: dict[str, Any]) -> None:
    _ensure_users_file()
    USERS_FILE.write_text(json.dumps(users, indent=2, ensure_ascii=False), encoding="utf-8")


def _hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    salt = bytes.fromhex(salt_hex) if salt_hex else os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return salt.hex(), dk.hex()


def register_user(full_name: str, email: str, password: str) -> tuple[bool, str, dict[str, Any] | None]:
    """Registers a new researcher account and returns (success, message, user_profile)."""
    clean_name = full_name.strip()
    clean_email = email.strip().lower()

    if len(clean_name) < 2:
        return False, "Please enter your full name.", None
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", clean_email):
        return False, "Please enter a valid academic or personal email address.", None
    if len(password) < 6:
        return False, "Password must be at least 6 characters long.", None

    users = _load_users()
    if clean_email in users:
        return False, "An account with this email already exists. Please sign in.", None

    salt_hex, hash_hex = _hash_password(password)
    user_id = hashlib.sha256(clean_email.encode("utf-8")).hexdigest()[:12]
    is_academic = clean_email.endswith(".edu") or ".ac." in clean_email or "university" in clean_email

    profile = {
        "user_id": f"user_{user_id}",
        "name": clean_name,
        "email": clean_email,
        "role": "Academic Scholar" if is_academic else "Researcher",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }

    users[clean_email] = {
        **profile,
        "salt": salt_hex,
        "password_hash": hash_hex,
    }
    _save_users(users)
    return True, "Workspace account created.", profile


def authenticate_user(email: str, password: str) -> tuple[bool, str, dict[str, Any] | None]:
    """Validates credentials and returns (success, message, user_profile)."""
    clean_email = email.strip().lower()
    users = _load_users()
    record = users.get(clean_email)
    if not record:
        return False, "No researcher account found with that email.", None

    _, candidate_hash = _hash_password(password, record.get("salt"))
    if not hmac.compare_digest(candidate_hash, record.get("password_hash", "")):
        return False, "Incorrect password. Please try again.", None

    profile = {
        "user_id": record["user_id"],
        "name": record["name"],
        "email": record["email"],
        "role": record.get("role", "Researcher"),
        "created_at": record.get("created_at", ""),
    }
    return True, "Signed in successfully.", profile


def sign_in_guest() -> dict[str, Any]:
    """Creates or resumes a shared guest sandbox workspace."""
    return {
        "user_id": "default_workspace",
        "name": "Guest Researcher",
        "email": "guest@researchlens.ai",
        "role": "Sandbox Access",
        "created_at": "",
    }


def get_current_user() -> dict[str, Any] | None:
    return st.session_state.get("auth_user")


def set_current_user(profile: dict[str, Any]) -> None:
    st.session_state["auth_user"] = profile
    # Clear cached workspace keys so they reload for this specific user
    for key in (
        "research_papers",
        "paper_analyses",
        "comparative_reports",
        "research_gaps",
        "_loaded_workspace_user",
    ):
        st.session_state.pop(key, None)


def logout_user() -> None:
    for key in (
        "auth_user",
        "research_papers",
        "paper_analyses",
        "comparative_reports",
        "research_gaps",
        "_loaded_workspace_user",
    ):
        st.session_state.pop(key, None)