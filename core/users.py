"""Backward-compatible import shim -> core.auth"""
from core.auth import User, UserStore
__all__ = ["User", "UserStore"]
