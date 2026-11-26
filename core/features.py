"""=============================================================================
CHANAKYA CONNECT - CORE DSA ENGINE
MODULE: features.py (Syllabus Enhancements & Advanced Features)

Data Structures & Algorithms:
  1. Disjoint Set Union (DSU / Union-Find) Communities:
     - Partitions connected student components into automated community clusters.
     - Implements Path Compression in find() and Union by Rank in union().
     - Time Complexity: O(E * alpha(V)) where alpha is inverse Ackermann (nearly linear).
  2. Inverted Index (dict[str, set[str]]) for Skill Matching:
     - Maps each technical skill (Python, Circuits, etc.) to student ID sets.
     - Jaccard skill similarity identifies complementary study partners.
  3. LIFO Dual-Stack Action History (Undo / Redo):
     - Uses Command Pattern backed by two LIFO Stacks (undo_stack & redo_stack).
     - Push/Pop: O(1) time complexity.
  4. FIFO Queue Notification Inbox (collections.deque):
     - Chronological FIFO inbox per student account.
  5. Study Groups & Communities:
     - In-memory group records, memberships, and threaded wall messaging.
=============================================================================
"""

from collections import deque
from dataclasses import dataclass, field
import time
from typing import Any, Callable


# =============================================================================
# 1. DISJOINT SET UNION (DSU / UNION-FIND) - COMMUNITY CLUSTERING
# =============================================================================

class DisjointSetUnion:
    """Disjoint Set Union (Union-Find) with Path Compression & Union by Rank.

    Complexity:
        Find: O(alpha(V)) with path compression
        Union: O(alpha(V)) with union by rank
        Total clustering: O(E * alpha(V)) approx O(E)
    """

    def __init__(self, elements: list[str] | None = None):
        elements = elements or []
        self.parent: dict[str, str] = {x: x for x in elements}
        self.rank: dict[str, int] = {x: 0 for x in elements}

    def make_set(self, x: str) -> None:
        if x not in self.parent:
            self.parent[x] = x
            self.rank[x] = 0

    def find(self, i: str) -> str:
        """Find representative root with two-pass Path Compression."""
        if i not in self.parent:
            self.parent[i] = i
            self.rank[i] = 0
            return i

        if self.parent[i] != i:
            self.parent[i] = self.find(self.parent[i])
        return self.parent[i]

    def union(self, i: str, j: str) -> bool:
        """Merge sets containing i and j using Union by Rank."""
        root_i = self.find(i)
        root_j = self.find(j)
        if root_i == root_j:
            return False  # Already in same community cluster

        if self.rank[root_i] < self.rank[root_j]:
            self.parent[root_i] = root_j
        elif self.rank[root_i] > self.rank[root_j]:
            self.parent[root_j] = root_i
        else:
            self.parent[root_j] = root_i
            self.rank[root_i] += 1
        return True

    def get_clusters(self) -> dict[str, list[str]]:
        """Return root -> list of member students in that cluster."""
        clusters: dict[str, list[str]] = {}
        for elem in self.parent.keys():
            root = self.find(elem)
            clusters.setdefault(root, []).append(elem)
        return clusters

    def components(self, min_size: int = 1) -> list[list[str]]:
        """Return all clusters with at least min_size members, sorted by size descending."""
        clusters = self.get_clusters()
        res = [sorted(members) for members in clusters.values() if len(members) >= min_size]
        res.sort(key=lambda c: (-len(c), c[0] if c else ""))
        return res


# =============================================================================
# 2. INVERTED INDEX - STUDY PARTNER & SKILL MATCHING
# =============================================================================

class InvertedIndex:
    """Inverted Index mapping technical skills to student username sets.

    Skill lookup: O(1)
    Skill matching: O(candidates)
    """

    def __init__(self):
        # skill (normalized lowercase) -> set of usernames
        self.index: dict[str, set[str]] = {}

    def add_user_skills(self, username: str, skills: list[str]) -> None:
        """Index a student's skills."""
        username = username.strip().lower()
        for skill in skills:
            norm = skill.strip().lower()
            if norm:
                self.index.setdefault(norm, set()).add(username)

    index_user = add_user_skills

    def remove_user(self, username: str) -> None:
        """Remove user from all skill index buckets."""
        username = username.strip().lower()
        for user_set in self.index.values():
            user_set.discard(username)

    def clear(self) -> None:
        """Clear all indexed skills."""
        self.index.clear()

    def update_user_skills(self, username: str, skills: list[str]) -> None:
        """Re-index updated student skills."""
        self.remove_user(username)
        self.add_user_skills(username, skills)

    def search_by_skill(self, skill: str) -> list[str]:
        """Return all students possessing a specific skill in O(1) time."""
        norm = skill.strip().lower()
        return sorted(self.index.get(norm, set()))

    def all_skills(self) -> list[tuple[str, int]]:
        """Return list of (skill, student_count) sorted by popularity."""
        items = [(skill, len(users)) for skill, users in self.index.items()]
        items.sort(key=lambda x: x[1], reverse=True)
        return items

    def match_partners(self, my_skills: list[str], exclude_user: str | None = None, limit: int = 5) -> list[tuple[str, float, list[str]]]:
        """Match potential study buddies based on complementary skill overlap."""
        exclude_user = exclude_user.strip().lower() if exclude_user else ""
        my_set = {s.strip().lower() for s in my_skills if s.strip()}
        if not my_set:
            return []

        # Find candidates who share at least one skill
        candidate_scores: dict[str, set[str]] = {}
        for skill in my_set:
            for candidate in self.index.get(skill, set()):
                if candidate != exclude_user:
                    candidate_scores.setdefault(candidate, set()).add(skill)

        results = []
        for cand, shared in candidate_scores.items():
            score = len(shared) / max(len(my_set), 1)
            results.append((cand, score, sorted(shared)))

        results.sort(key=lambda x: (x[1], len(x[2])), reverse=True)
        return results[:limit]


# =============================================================================
# 3. LIFO DUAL-STACK - UNDO / REDO ACTION HISTORY
# =============================================================================

@dataclass
class Action:
    """An invertible command object stored on the ActionStack."""
    description: str
    undo_fn: Callable[[], None]
    redo_fn: Callable[[], None] | None = None
    timestamp: float = field(default_factory=time.time)


class ActionStack:
    """Command Pattern backed by dual LIFO Stacks (undo_stack & redo_stack).

    Push: O(1)
    Pop: O(1)
    """

    def __init__(self, max_history: int = 25):
        self.undo_stack: list[Action] = []
        self.redo_stack: list[Action] = []
        self.max_history = max_history

    def record(self, description: str, undo_fn: Callable[[], None], redo_fn: Callable[[], None] | None = None) -> None:
        """Record an invertible action onto the undo stack in O(1) time."""
        action = Action(description=description, undo_fn=undo_fn, redo_fn=redo_fn)
        self.undo_stack.append(action)
        if len(self.undo_stack) > self.max_history:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def undo(self) -> str | None:
        """Pop top action from undo_stack, execute inverse lambda, push to redo_stack."""
        if not self.undo_stack:
            return None
        action = self.undo_stack.pop()
        try:
            action.undo_fn()
            self.redo_stack.append(action)
            return action.description
        except Exception:
            return None

    def redo(self) -> str | None:
        """Re-apply an undone action from redo_stack."""
        if not self.redo_stack:
            return None
        action = self.redo_stack.pop()
        try:
            if action.redo_fn:
                action.redo_fn()
            self.undo_stack.append(action)
            return action.description
        except Exception:
            return None

    def can_undo(self) -> bool:
        return len(self.undo_stack) > 0

    def can_redo(self) -> bool:
        return len(self.redo_stack) > 0

    def peek_undo(self) -> str | None:
        return self.undo_stack[-1].description if self.undo_stack else None


# =============================================================================
# 4. FIFO NOTIFICATIONS INBOX (collections.deque)
# =============================================================================

@dataclass
class Notification:
    id: int
    user: str
    kind: str  # "request", "like", "comment", "group"
    message: str
    actor: str = ""
    post_id: int | None = None
    group_id: int | None = None
    timestamp: float = field(default_factory=time.time)
    read: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "user": self.user,
            "kind": self.kind,
            "message": self.message,
            "actor": self.actor,
            "post_id": self.post_id,
            "group_id": self.group_id,
            "timestamp": self.timestamp,
            "read": self.read,
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Notification":
        return Notification(
            id=int(data["id"]),
            user=str(data["user"]).strip().lower(),
            kind=str(data.get("kind", "info")),
            message=str(data.get("message", "")),
            actor=str(data.get("actor", "")),
            post_id=data.get("post_id"),
            group_id=data.get("group_id"),
            timestamp=float(data.get("timestamp", time.time())),
            read=bool(data.get("read", False)),
        )


class NotificationStore:
    """Manages student notifications via per-user FIFO Queues."""

    def __init__(self):
        # username -> deque[Notification]
        self._inboxes: dict[str, deque[Notification]] = {}
        self._next_id = 1

    def push(self, user: str, kind: str, message: str, actor: str = "", post_id: int | None = None, group_id: int | None = None) -> Notification:
        user = user.strip().lower()
        notif = Notification(
            id=self._next_id,
            user=user,
            kind=kind,
            message=message,
            actor=actor,
            post_id=post_id,
            group_id=group_id,
            timestamp=time.time(),
            read=False,
        )
        self._next_id += 1
        if user not in self._inboxes:
            self._inboxes[user] = deque()
        self._inboxes[user].appendleft(notif)  # Newest first for inbox display
        return notif

    def for_user(self, user: str, unread_only: bool = False, limit: int = 40) -> list[Notification]:
        user = user.strip().lower()
        items = list(self._inboxes.get(user, deque()))
        if unread_only:
            items = [n for n in items if not n.read]
        return items[:limit]

    def unread_count(self, user: str) -> int:
        user = user.strip().lower()
        return sum(1 for n in self._inboxes.get(user, deque()) if not n.read)

    def mark_read(self, user: str, notif_id: int) -> bool:
        user = user.strip().lower()
        for n in self._inboxes.get(user, deque()):
            if n.id == notif_id:
                n.read = True
                return True
        return False

    def mark_all_read(self, user: str) -> int:
        user = user.strip().lower()
        count = 0
        for n in self._inboxes.get(user, deque()):
            if not n.read:
                n.read = True
                count += 1
        return count

    def get_all(self, user: str, limit: int = 50) -> list[Notification]:
        return self.for_user(user, unread_only=False, limit=limit)

    def to_dict(self) -> dict[str, list[dict[str, Any]]]:
        return {u: [n.to_dict() for n in q] for u, q in self._inboxes.items()}

    def to_list(self) -> list[dict[str, Any]]:
        out = []
        for q in self._inboxes.values():
            out.extend([n.to_dict() for n in q])
        return out

    def load(self, data: Any) -> None:
        self._inboxes.clear()
        max_id = 0
        items = []
        if isinstance(data, dict):
            for user, notifs in data.items():
                if isinstance(notifs, list):
                    items.extend(notifs)
        elif isinstance(data, list):
            items = data

        for item in items:
            if isinstance(item, dict):
                n = Notification.from_dict(item)
                if n.id > max_id:
                    max_id = n.id
                if n.user not in self._inboxes:
                    self._inboxes[n.user] = deque()
                self._inboxes[n.user].append(n)
        self._next_id = max_id + 1


# =============================================================================
# 5. STUDY GROUPS & COMMUNITIES
# =============================================================================

@dataclass
class GroupMessage:
    id: int
    group_id: int
    author: str
    text: str
    timestamp: float = field(default_factory=time.time)
    image_path: str | None = None
    reply_to: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "group_id": self.group_id,
            "author": self.author,
            "text": self.text,
            "timestamp": self.timestamp,
            "image_path": self.image_path,
            "reply_to": self.reply_to,
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "GroupMessage":
        return GroupMessage(
            id=int(data["id"]),
            group_id=int(data["group_id"]),
            author=str(data["author"]).strip().lower(),
            text=str(data.get("text", "")),
            timestamp=float(data.get("timestamp", time.time())),
            image_path=data.get("image_path"),
            reply_to=data.get("reply_to"),
        )


@dataclass
class Group:
    id: int
    name: str
    description: str = ""
    owner: str = ""
    created_at: float = field(default_factory=time.time)
    members: set[str] = field(default_factory=set)
    wall: list[GroupMessage] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "owner": self.owner,
            "created_at": self.created_at,
            "members": sorted(self.members),
            "wall": [msg.to_dict() for msg in self.wall],
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Group":
        raw_msgs = data.get("wall", [])
        parsed_msgs = [GroupMessage.from_dict(m) for m in raw_msgs if isinstance(m, dict)]
        return Group(
            id=int(data["id"]),
            name=str(data["name"]).strip(),
            description=str(data.get("description", "")).strip(),
            owner=str(data.get("owner", "")).strip().lower(),
            created_at=float(data.get("created_at", time.time())),
            members={str(m).strip().lower() for m in data.get("members", [])},
            wall=parsed_msgs,
        )


class GroupStore:
    """Manages student study groups, circle walls, and graph communities (DSU)."""

    def __init__(self):
        self._groups: dict[int, Group] = {}
        self._next_group_id = 1
        self._next_msg_id = 1

    @property
    def groups(self) -> dict[int, Group]:
        return self._groups

    def create(self, name: str, owner: str = "", description: str = "") -> Group:
        owner = owner.strip().lower()
        g = Group(
            id=self._next_group_id,
            name=name.strip(),
            description=description.strip(),
            owner=owner,
            created_at=time.time(),
            members={owner} if owner else set(),
            wall=[],
        )
        self._groups[g.id] = g
        self._next_group_id += 1
        return g

    def get(self, group_id: int) -> Group | None:
        return self._groups.get(group_id)

    def all(self) -> list[Group]:
        return list(self._groups.values())

    def delete(self, group_id: int) -> bool:
        if group_id in self._groups:
            del self._groups[group_id]
            return True
        return False

    def groups_of(self, username: str) -> list[Group]:
        u = username.strip().lower()
        return [g for g in self._groups.values() if u in g.members]

    def add(self, group_id: int, user: str) -> bool:
        g = self.get(group_id)
        if not g:
            return False
        u = user.strip().lower()
        if u in g.members:
            return False
        g.members.add(u)
        return True

    def remove(self, group_id: int, user: str) -> bool:
        g = self.get(group_id)
        if not g:
            return False
        u = user.strip().lower()
        if u not in g.members:
            return False
        g.members.remove(u)
        return True

    def add_member(self, group_id: int, user: str) -> bool:
        return self.add(group_id, user)

    def remove_member(self, group_id: int, user: str) -> bool:
        return self.remove(group_id, user)

    def find_message(self, group_id: int, msg_id: int) -> GroupMessage | None:
        g = self.get(group_id)
        if not g:
            return None
        for m in g.wall:
            if m.id == msg_id:
                return m
        return None

    def post(self, group_id: int, author: str, text: str, image_path: str | None = None, reply_to: int | None = None) -> GroupMessage | None:
        return self.post_message(group_id, author, text, image_path, reply_to)

    def post_message(self, group_id: int, author: str, text: str, image_path: str | None = None, reply_to: int | None = None) -> GroupMessage | None:
        g = self.get(group_id)
        if not g:
            return None
        msg = GroupMessage(
            id=self._next_msg_id,
            group_id=group_id,
            author=author.strip().lower(),
            text=text.strip(),
            timestamp=time.time(),
            image_path=image_path,
            reply_to=reply_to,
        )
        self._next_msg_id += 1
        g.wall.append(msg)
        return msg

    def wall(self, group_id: int, limit: int = 50) -> list[GroupMessage]:
        g = self.get(group_id)
        if not g:
            return []
        return list(reversed(g.wall))[:limit]

    def communities(self, graph: Any, min_size: int = 1) -> list[list[str]]:
        dsu = DisjointSetUnion()
        for node in graph.nodes():
            dsu.make_set(node)
        for u in graph.nodes():
            for v in graph.neighbors(u):
                dsu.union(u, v)
        return dsu.components(min_size)

    def community_of(self, target: str, graph: Any) -> list[str] | None:
        t = target.strip().lower()
        comps = self.communities(graph, min_size=1)
        for comp in comps:
            if t in comp:
                return comp
        return [t] if target in graph.nodes() else None

    def to_dict(self) -> dict[str, dict[str, Any]]:
        return {str(gid): g.to_dict() for gid, g in self._groups.items()}

    def to_list(self) -> list[dict[str, Any]]:
        return [g.to_dict() for g in self._groups.values()]

    def load(self, data: Any) -> None:
        self._groups.clear()
        max_gid = 0
        max_mid = 0
        items = []
        if isinstance(data, dict):
            items = list(data.values())
        elif isinstance(data, list):
            items = data
        for item in items:
            if isinstance(item, dict):
                g = Group.from_dict(item)
                if g.id > max_gid:
                    max_gid = g.id
                for m in g.wall:
                    if m.id > max_mid:
                        max_mid = m.id
                self._groups[g.id] = g
        self._next_group_id = max_gid + 1
        self._next_msg_id = max_mid + 1


# Backward compatibility aliases
NotificationManager = NotificationStore
GroupManager = GroupStore
SkillsIndex = InvertedIndex
