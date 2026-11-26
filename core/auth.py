"""=============================================================================
CHANAKYA CONNECT - CORE DSA ENGINE
MODULE: auth.py (Part 1 of Syllabus: Accounts & Security)

Data Structures & Algorithms:
  1. Hash Table (dict[str, User]): O(1) average-time user lookup & insertion.
  2. PBKDF2-HMAC-SHA256: Cryptographic salted password hashing with 300,000
     iterations and unique 16-byte random salts per student account.
=============================================================================
"""

from dataclasses import dataclass, field, asdict
import hashlib
import secrets
from typing import Any


# ---------- Password Hashing & Verification (PBKDF2-HMAC-SHA256) ----------

def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    """Generate or compute (salt, pw_hash) using PBKDF2-HMAC-SHA256.

    Time Complexity: O(iterations) -> 300,000 SHA-256 rounds.
    Space Complexity: O(1).
    """
    if salt is None:
        salt = secrets.token_hex(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        300_000,
    ).hex()
    return salt, digest


def verify_password(password: str, salt: str, stored_hash: str) -> bool:
    """Verify password against stored salt and hash using timing-safe comparison."""
    if not password or not salt or not stored_hash:
        return False

    # 1. Primary: Standard PBKDF2-HMAC-SHA256
    try:
        _, pbkdf2_digest = hash_password(password, salt)
        if secrets.compare_digest(pbkdf2_digest, stored_hash):
            return True
    except Exception:
        pass

    # 2. Backward compatibility with legacy SHA-256 (salt + password)
    try:
        legacy_digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
        if secrets.compare_digest(legacy_digest, stored_hash):
            return True
    except Exception:
        pass

    return False


# ---------- User Profile Model ----------

@dataclass
class User:
    """Represents a student account node."""
    username: str
    salt: str
    pw_hash: str
    name: str = ""
    programme: str = ""
    year: str = ""
    bio: str = ""
    skills: list[str] = field(default_factory=list)

    def profile(self) -> dict[str, Any]:
        """Return public student profile without sensitive credential data."""
        return {
            "username": self.username,
            "name": self.name,
            "programme": self.programme,
            "year": str(self.year),
            "bio": self.bio,
            "skills": list(self.skills),
        }

    def to_dict(self) -> dict[str, Any]:
        """Serialize user instance for snapshot persistence."""
        return asdict(self)

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "User":
        """Reconstruct User instance from dictionary representation."""
        raw_skills = data.get("skills", [])
        if isinstance(raw_skills, str):
            skills = [s.strip() for s in raw_skills.split(",") if s.strip()]
        elif isinstance(raw_skills, list):
            if raw_skills and all(len(s) == 1 for s in raw_skills):
                rejoined = "".join(raw_skills).strip()
                skills = [rejoined] if rejoined else []
            else:
                skills = [str(s).strip() for s in raw_skills if str(s).strip()]
        else:
            skills = []

        return User(
            username=str(data.get("username", "")).strip().lower(),
            salt=str(data.get("salt", "")),
            pw_hash=str(data.get("pw_hash", data.get("digest", ""))),
            name=str(data.get("name", "")).strip(),
            programme=str(data.get("programme", "")).strip(),
            year=str(data.get("year", "")).strip(),
            bio=str(data.get("bio", "")).strip(),
            skills=skills,
        )


# ---------- User Store (Hash Table) ----------

class UserStore:
    """In-Memory Hash Table (dict[str, User]) for O(1) student accounts."""

    def __init__(self):
        self._users: dict[str, User] = {}

    def add(self, user: User) -> None:
        """Insert or update user in O(1) time."""
        self._users[user.username] = user

    def get(self, username: str) -> User | None:
        """Lookup user in O(1) time."""
        if not username:
            return None
        return self._users.get(username.strip().lower())

    def exists(self, username: str) -> bool:
        """Check user existence in O(1) time."""
        if not username:
            return False
        return username.strip().lower() in self._users

    def all(self) -> list[User]:
        """Return list of all registered users in O(V) time."""
        return list(self._users.values())

    def count(self) -> int:
        """Return total count of registered students in O(1) time."""
        return len(self._users)

    def to_dict(self) -> dict[str, dict[str, Any]]:
        return {u.username: u.to_dict() for u in self._users.values()}

    def to_list(self) -> list[dict[str, Any]]:
        return [u.to_dict() for u in self._users.values()]

    def load(self, data: list[dict[str, Any]] | dict[str, dict[str, Any]]) -> None:
        self._users.clear()
        if isinstance(data, list):
            for item in data:
                u = User.from_dict(item)
                self.add(u)
        elif isinstance(data, dict):
            for username, item in data.items():
                if "username" not in item:
                    item["username"] = username
                u = User.from_dict(item)
                self.add(u)
