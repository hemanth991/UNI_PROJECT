"""Backward-compatible import shim -> core.auth"""
from core.auth import hash_password, verify_password
__all__ = ["hash_password", "verify_password"]
