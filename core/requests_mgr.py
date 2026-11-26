"""Backward-compatible import shim -> core.network"""
from core.network import RequestsQueue, RequestManager
__all__ = ["RequestsQueue", "RequestManager"]
