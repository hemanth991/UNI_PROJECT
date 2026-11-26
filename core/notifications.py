"""Backward-compatible import shim -> core.features"""
from core.features import Notification, NotificationStore, NotificationManager
__all__ = ["Notification", "NotificationStore", "NotificationManager"]
