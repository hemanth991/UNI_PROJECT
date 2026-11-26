"""Backward-compatible import shim -> core.features"""
from core.features import Group, GroupStore, GroupManager, GroupMessage, DisjointSetUnion
__all__ = ["Group", "GroupStore", "GroupManager", "GroupMessage", "DisjointSetUnion"]
