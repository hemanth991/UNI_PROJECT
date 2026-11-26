"""=============================================================================
CHANAKYA CONNECT - CORE DSA ENGINE
MODULE: search.py (Part 4 of Syllabus: Trie Prefix Autocomplete)

Data Structures & Algorithms:
  1. Trie (Prefix Tree):
     - Multi-way tree where each edge represents an alphanumeric character.
     - Insertion: O(L) time where L is the length of the student's name/username.
     - Prefix Search: O(L) time to locate the prefix node (completely independent
       of the total number of students in the network N!).
  2. Stack-based Depth-First Search (DFS) Traversal:
     - Uses a LIFO Stack to traverse the subtree rooted at the prefix node and
       collect top M autocomplete suggestions in O(M) time.
=============================================================================
"""

from typing import Any


class TrieNode:
    """A single node within the Prefix Tree (Trie)."""

    def __init__(self):
        # char -> TrieNode
        self.children: dict[str, TrieNode] = {}
        # True if this node completes an indexed keyword (username or name token)
        self.is_terminal: bool = False
        # List of student usernames that match this prefix
        self.usernames: list[str] = []


class Trie:
    """Prefix Tree (Trie) supporting live student autocomplete search."""

    def __init__(self):
        self.root = TrieNode()

    def insert(self, key: str, username: str) -> None:
        """Insert a key (username, full name, or word token) into the Trie.

        Time Complexity: O(L) where L = len(key).
        Space Complexity: O(L).
        """
        if not key or not username:
            return
        key = key.strip().lower()
        username = username.strip().lower()

        curr = self.root
        for char in key:
            if char not in curr.children:
                curr.children[char] = TrieNode()
            curr = curr.children[char]
            if username not in curr.usernames:
                curr.usernames.append(username)
        curr.is_terminal = True

    def index_user(self, username: str, name: str = "") -> None:
        """Index a student's username and all whitespace tokens of their name."""
        username = username.strip().lower()
        self.insert(username, username)
        if name:
            self.insert(name.strip().lower(), username)
            for token in name.strip().lower().split():
                if token:
                    self.insert(token, username)

    def autocomplete(self, prefix: str, limit: int = 8) -> list[str]:
        """Find matching usernames for prefix using Stack-based DFS traversal.

        Time Complexity:
            O(L) to navigate prefix + O(M) to collect matching user nodes.
        Space Complexity:
            O(L + M) for DFS stack and matches list.

        Returns:
            List of matching student usernames (up to limit).
        """
        if not prefix:
            return []
        prefix = prefix.strip().lower()

        # Step 1: Navigate to prefix root node in O(L) time
        curr = self.root
        for char in prefix:
            if char not in curr.children:
                return []
            curr = curr.children[char]

        # Step 2: Traverse prefix subtree via DFS Stack to gather matches
        matches: list[str] = []
        seen: set[str] = set()

        stack = [curr]
        while stack and len(matches) < limit:
            node = stack.pop()
            for u in node.usernames:
                if u not in seen:
                    seen.add(u)
                    matches.append(u)
                    if len(matches) >= limit:
                        break
            # Push children to stack
            for child in node.children.values():
                stack.append(child)

        return matches

    def search_prefix(self, prefix: str, limit: int = 8) -> list[str]:
        """Alias for autocomplete to match engine interface."""
        return self.autocomplete(prefix, limit)

    def clear(self) -> None:
        """Reset the Trie."""
        self.root = TrieNode()
