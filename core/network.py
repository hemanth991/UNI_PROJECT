"""=============================================================================
CHANAKYA CONNECT - CORE DSA ENGINE
MODULE: network.py (Part 2 of Syllabus: Graph G(V, E) & Connections)

Data Structures & Algorithms:
  1. Adjacency List (dict[str, set[str]]):
     - Undirected graph G(V, E) mapping students to connected neighbors.
     - Sets guarantee O(1) edge lookups and prevent multi-edges or self-loops.
  2. Breadth-First Search (BFS) using a FIFO Queue (collections.deque):
     - Traverses the graph level-by-level to compute exact degrees of separation
       and the guaranteed shortest connection path between any two students.
     - Time Complexity: O(V + E) | Space Complexity: O(V).
  3. Set Intersection for Mutual Connections:
     - N(u) ∩ N(v) in O(min(deg(u), deg(v))) time.
  4. Jaccard Similarity Coefficient ("People You May Know"):
     - J(u, v) = |N(u) ∩ N(v)| / |N(u) ∪ N(v)| over 2-hop graph neighborhood.
  5. FIFO Directed Requests Queue (collections.deque):
     - Manages incoming/outgoing connection requests in first-in, first-out order.
=============================================================================
"""

from collections import deque
from typing import Any


class Graph:
    """In-memory undirected graph G(V, E) implemented via Adjacency List."""

    def __init__(self):
        # Adjacency list: username -> set of connected usernames
        self.adj: dict[str, set[str]] = {}

    # ---------- Node & Edge Operations ----------

    def add_node(self, user: str) -> None:
        """Add a student vertex V in O(1) time."""
        user = user.strip().lower()
        if user not in self.adj:
            self.adj[user] = set()

    def remove_node(self, user: str) -> None:
        """Remove vertex and all its incident edges in O(deg(u)) time."""
        user = user.strip().lower()
        if user in self.adj:
            neighbors = list(self.adj[user])
            for nb in neighbors:
                self.adj[nb].discard(user)
            del self.adj[user]

    def add_edge(self, u: str, v: str) -> bool:
        """Create undirected edge (u, v) in O(1) time. Eliminates self-loops."""
        u, v = u.strip().lower(), v.strip().lower()
        if u == v:
            return False
        self.add_node(u)
        self.add_node(v)
        self.adj[u].add(v)
        self.adj[v].add(u)
        return True

    def remove_edge(self, u: str, v: str) -> None:
        """Remove undirected edge (u, v) in O(1) time."""
        u, v = u.strip().lower(), v.strip().lower()
        if u in self.adj:
            self.adj[u].discard(v)
        if v in self.adj:
            self.adj[v].discard(u)

    def has_edge(self, u: str, v: str) -> bool:
        """Check connection existence in O(1) time."""
        u, v = u.strip().lower(), v.strip().lower()
        return u in self.adj and v in self.adj[u]

    def neighbors(self, user: str) -> set[str]:
        """Return the neighborhood set N(u) in O(1) time."""
        return set(self.adj.get(user.strip().lower(), set()))

    def degree(self, user: str) -> int:
        """Return student's degree deg(u) in O(1) time."""
        return len(self.adj.get(user.strip().lower(), set()))

    def all_nodes(self) -> list[str]:
        return list(self.adj.keys())

    def nodes(self) -> list[str]:
        return list(self.adj.keys())

    def edge_count(self) -> int:
        """Total undirected edges |E| in O(V) time."""
        return sum(len(nbs) for nbs in self.adj.values()) // 2

    # ---------- Breadth-First Search (BFS) Shortest Connection Chain ----------

    def bfs_shortest_path(self, start: str, target: str) -> tuple[int, list[str]]:
        """Compute the shortest path and degrees of separation via BFS.

        Algorithm:
            Uses a FIFO Queue (collections.deque) and a predecessor dictionary.
            Since edge weights are uniform (1 hop), BFS guarantees the first time
            target is popped from the queue, it has been reached along the minimum
            number of hops.

        Time Complexity: O(V + E)
        Space Complexity: O(V) for visited set & parent dictionary.

        Returns:
            (distance, path_list). If disconnected, returns (-1, []).
        """
        start, target = start.strip().lower(), target.strip().lower()
        if start == target:
            return 0, [start]
        if start not in self.adj or target not in self.adj:
            return -1, []

        queue = deque([start])
        visited = {start}
        parent: dict[str, str] = {}

        while queue:
            curr = queue.popleft()
            if curr == target:
                # Reconstruct path by tracing predecessor pointers
                path = []
                step = target
                while step:
                    path.append(step)
                    step = parent.get(step)
                path.reverse()
                return len(path) - 1, path

            for neighbor in self.adj.get(curr, set()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = curr
                    queue.append(neighbor)

        return -1, []

    def shortest_path(self, start: str, target: str) -> list[str] | None:
        """Return shortest path as list of usernames, or None if disconnected."""
        dist, path = self.bfs_shortest_path(start, target)
        return path if dist >= 0 else None

    def degree_of_connection(self, start: str, target: str) -> int | None:
        """Return degrees of separation (number of edges), or None if disconnected."""
        dist, _ = self.bfs_shortest_path(start, target)
        return dist if dist >= 0 else None

    # ---------- Mutual Connections (Set Intersection) ----------

    def mutual_connections(self, u: str, v: str) -> list[str]:
        """Find common friends via Set Intersection: N(u) ∩ N(v).

        Time Complexity: O(min(deg(u), deg(v)))
        Space Complexity: O(mutual)
        """
        nu = self.neighbors(u)
        nv = self.neighbors(v)
        return sorted(nu.intersection(nv))

    def mutual(self, u: str, v: str) -> set[str]:
        """Return set of common neighbors."""
        return set(self.mutual_connections(u, v))

    # ---------- Jaccard Similarity Recommendations ("People You May Know") ----------

    def jaccard_suggestions(self, user: str, limit: int = 5) -> list[tuple[str, float, int]]:
        """Rank un-connected students by 2-hop neighborhood overlap.

        Formula:
            J(u, v) = |N(u) ∩ N(v)| / |N(u) ∪ N(v)|

        Time Complexity: O(deg(u) * deg_avg)
        Returns:
            list of tuples: (candidate_username, jaccard_score, mutual_count)
        """
        user = user.strip().lower()
        direct_friends = self.neighbors(user)
        if not direct_friends:
            return []

        # Find 2-hop candidates
        candidates: set[str] = set()
        for friend in direct_friends:
            for fof in self.neighbors(friend):
                if fof != user and fof not in direct_friends:
                    candidates.add(fof)

        scored = []
        for cand in candidates:
            cand_friends = self.neighbors(cand)
            intersection = len(direct_friends.intersection(cand_friends))
            union = len(direct_friends.union(cand_friends))
            if union > 0 and intersection > 0:
                score = intersection / union
                scored.append((cand, score, intersection))

        # Sort descending by Jaccard score, then mutual count
        scored.sort(key=lambda x: (x[1], x[2]), reverse=True)
        return scored[:limit]

    def suggestions(self, user: str, limit: int = 5) -> list[tuple[str, float, int]]:
        """Alias for jaccard_suggestions."""
        return self.jaccard_suggestions(user, limit)

    # ---------- Graph Visualization Data Export ----------

    def export_for_viz(self) -> dict[str, Any]:
        """Export graph vertices V and edges E for HTML5 Canvas rendering."""
        return self.to_visual_data()

    def to_visual_data(self, current_user: str | None = None, community_map: dict[str, int] | None = None) -> dict[str, Any]:
        """Export nodes and links with degree, community, and active highlight info."""
        community_map = community_map or {}
        nodes = []
        for u, nbs in self.adj.items():
            nodes.append({
                "id": u,
                "degree": len(nbs),
                "is_current": (u == current_user),
                "group": community_map.get(u, 0),
            })
        links = []
        seen = set()
        for u, nbs in self.adj.items():
            for v in nbs:
                edge = tuple(sorted([u, v]))
                if edge not in seen:
                    seen.add(edge)
                    links.append({"source": edge[0], "target": edge[1]})
        return {"nodes": nodes, "links": links}

    # ---------- Snapshot Serialization ----------

    def to_dict(self) -> dict[str, list[str]]:
        return {u: sorted(nbs) for u, nbs in self.adj.items()}

    def load(self, data: dict[str, list[str]] | list[dict[str, Any]]) -> None:
        self.adj.clear()
        if isinstance(data, dict):
            for u, nbs in data.items():
                u = str(u).strip().lower()
                self.add_node(u)
                if isinstance(nbs, list):
                    for v in nbs:
                        self.add_edge(u, str(v))
        elif isinstance(data, list):
            for edge in data:
                u = edge.get("from") or edge.get("u") or edge.get("source")
                v = edge.get("to") or edge.get("v") or edge.get("target")
                if u and v:
                    self.add_edge(str(u), str(v))


# =============================================================================
# DIRECTED CONNECTION REQUESTS (FIFO Queue: collections.deque)
# =============================================================================

class RequestsQueue:
    """Manages directed friendship requests using FIFO Queues (collections.deque).

    Enqueue: O(1)
    Dequeue / Process: O(1)
    """

    def __init__(self):
        # recipient -> deque of sender usernames (FIFO)
        self.inbox: dict[str, deque[str]] = {}
        # sender -> set of recipient usernames
        self.outbox: dict[str, set[str]] = {}

    def send(self, sender: str, recipient: str) -> bool:
        """Push a directed request edge to recipient's FIFO queue in O(1) time."""
        sender, recipient = sender.strip().lower(), recipient.strip().lower()
        if sender == recipient:
            return False
        if recipient not in self.inbox:
            self.inbox[recipient] = deque()
        if sender not in self.outbox:
            self.outbox[sender] = set()

        if sender in self.inbox[recipient]:
            return False

        self.inbox[recipient].append(sender)
        self.outbox[sender].add(recipient)
        return True

    def accept(self, recipient: str, sender: str) -> bool:
        """Process connection request (pop from queue) in O(R) time."""
        return self._remove(sender, recipient)

    def reject(self, recipient: str, sender: str) -> bool:
        """Decline and remove pending request in O(R) time."""
        return self._remove(sender, recipient)

    def cancel(self, sender: str, recipient: str) -> bool:
        """Cancel outgoing request in O(R) time."""
        return self._remove(sender, recipient)

    def _remove(self, sender: str, recipient: str) -> bool:
        sender, recipient = sender.strip().lower(), recipient.strip().lower()
        found = False
        if recipient in self.inbox:
            q = self.inbox[recipient]
            if sender in q:
                q.remove(sender)
                found = True
        if sender in self.outbox:
            self.outbox[sender].discard(recipient)
        return found

    def incoming(self, user: str) -> list[str]:
        """Return incoming requests in chronological FIFO order."""
        user = user.strip().lower()
        return list(self.inbox.get(user, deque()))

    def outgoing(self, user: str) -> list[str]:
        user = user.strip().lower()
        return sorted(self.outbox.get(user, set()))

    def is_pending(self, sender: str, recipient: str) -> bool:
        sender, recipient = sender.strip().lower(), recipient.strip().lower()
        return recipient in self.outbox.get(sender, set())

    def to_dict(self) -> dict[str, list[str]]:
        return {u: list(q) for u, q in self.inbox.items() if q}

    def load(self, data: dict[str, list[str]]) -> None:
        self.inbox.clear()
        self.outbox.clear()
        if isinstance(data, dict):
            for recipient, senders in data.items():
                for s in senders:
                    self.send(str(s), str(recipient))


# Backward compatibility alias
RequestManager = RequestsQueue
