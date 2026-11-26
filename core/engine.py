"""Master Application Engine coordinates all in-memory Data Structures & Algorithms.

Strictly adheres to project problem statement:
    "Storage only keeps the data. All graph computations (suggestions, degrees,
     paths, feed) must run in your Python code on data structures held in memory,
     not through database queries.
     Keep the core engine (data structures and algorithms) separate from the interface,
     so a console or web front end calls the same functions."
"""

import time
from typing import Any

from core.security import hash_password, verify_password
from core.users import User, UserStore
from core.trie import Trie
from core.graph import Graph
from core.requests_mgr import RequestManager
from core.posts import Post, PostStore, Comment
from core.notifications import NotificationManager
from core.groups import GroupManager, Group
from core.undo import ActionStack
from core.skills_index import SkillsIndex
import core.storage as storage


class EngineError(Exception):
    """Business rule or validation exception that can be displayed to user."""
    pass


class Engine:
    """Master Facade uniting all in-memory DSA components."""

    def __init__(self, db_path: str = "data.json"):
        self.db_path = db_path
        self.users = UserStore()
        self.trie = Trie()
        self.graph = Graph()
        self.requests = RequestManager()
        self.posts = PostStore()
        self.notifications = NotificationManager()
        self.groups = GroupManager()
        self.skills_index = SkillsIndex()
        self.action_stack = ActionStack()
        self.current_user: str | None = None

        self._load()

    # ---------- Persistence & State Sync ----------

    def _load(self) -> None:
        """Load JSON snapshot into in-memory data structures."""
        data = storage.load(self.db_path)
        if not data:
            return

        self.users.load(data.get("users", []))
        self.graph.load(data.get("graph", {}))
        self.requests.load(data.get("requests", {}))
        self.posts.load(data.get("posts", {}))
        self.notifications.load(data.get("notifications", {}))
        self.groups.load(data.get("groups", {}))

        # Re-index all users into Trie and Inverted Skills Index
        self.trie.clear()
        self.skills_index.clear()
        for user in self.users.all():
            self.graph.add_node(user.username)
            self._index_user(user)

    def _save(self) -> None:
        """Persist in-memory state snapshot atomically to JSON."""
        storage.save(self.db_path, {
            "users": self.users.to_list(),
            "graph": self.graph.to_dict(),
            "requests": self.requests.to_dict(),
            "posts": self.posts.to_dict(),
            "notifications": self.notifications.to_dict(),
            "groups": self.groups.to_dict(),
        })

    def _index_user(self, user: User) -> None:
        """Index user into Trie for prefix search and Inverted Index for skills matching."""
        self.trie.insert(user.username, user.username)
        if user.name:
            self.trie.insert(user.name, user.username)
            for word in user.name.split():
                self.trie.insert(word, user.username)

        self.skills_index.index_user(user.username, user.skills)

    def _rebuild_indices(self) -> None:
        """Rebuild Trie and Skills Index when a profile changes."""
        self.trie.clear()
        self.skills_index.clear()
        for user in self.users.all():
            self._index_user(user)

    # ---------- Auth & Validation Helpers ----------

    def _require_login(self) -> str:
        if not self.current_user:
            raise EngineError("Please log in first.")
        return self.current_user

    def _require_user(self, username: str) -> User:
        username = (username or "").strip().lower()
        user = self.users.get(username)
        if not user:
            raise EngineError(f"User '@{username}' not found.")
        return user

    def _to_int(self, value: Any, label: str) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            raise EngineError(f"{label} must be an integer.")

    # ---------- Part 1: Accounts ----------

    def signup(
        self,
        username: str,
        password: str,
        name: str = "",
        programme: str = "",
        year: str = "",
        bio: str = "",
        skills: list[str] | str | None = None,
    ) -> User:
        """Register a new student with unique username and hashed password."""
        username = (username or "").strip().lower()
        if not username or not password:
            raise EngineError("Username and password are required.")
        if len(username) < 3 or len(username) > 24:
            raise EngineError("Username must be between 3 and 24 characters.")
        if len(password) < 6:
            raise EngineError("Password must be at least 6 characters.")
        if self.users.exists(username):
            raise EngineError(f"Username '@{username}' is already taken.")

        # Clean skills
        if isinstance(skills, str):
            clean_skills = [s.strip() for s in skills.split(",") if s.strip()]
        elif isinstance(skills, list):
            clean_skills = [str(s).strip() for s in skills if str(s).strip()]
        else:
            clean_skills = []

        salt, pw_hash = hash_password(password)
        user = User(
            username=username,
            salt=salt,
            pw_hash=pw_hash,
            name=(name or "").strip(),
            programme=(programme or "").strip(),
            year=str(year or "").strip(),
            bio=(bio or "").strip(),
            skills=clean_skills,
        )
        self.users.add(user)
        self.graph.add_node(username)
        self._index_user(user)
        self._save()
        return user

    def login(self, username: str, password: str) -> User:
        """Verify credentials and set current session user."""
        username = (username or "").strip().lower()
        user = self.users.get(username)
        if not user or not verify_password(password, user.salt, user.pw_hash):
            raise EngineError("Invalid username or password.")
        self.current_user = user.username
        return user

    def logout(self) -> None:
        self.current_user = None

    def view_profile(self, username: str) -> dict[str, Any]:
        """View profile of any student."""
        return self._require_user(username).profile()

    def edit_profile(
        self,
        name: str | None = None,
        programme: str | None = None,
        year: str | None = None,
        bio: str | None = None,
        skills: list[str] | str | None = None,
    ) -> dict[str, Any]:
        """Update profile details of logged-in user."""
        me = self._require_login()
        user = self.users.get(me)
        if not user:
            raise EngineError("User not found.")

        rebuild_needed = False
        if name is not None and name.strip() != user.name:
            user.name = name.strip()
            rebuild_needed = True

        if programme is not None:
            user.programme = programme.strip()
        if year is not None:
            user.year = str(year).strip()
        if bio is not None:
            user.bio = bio.strip()

        if skills is not None:
            if isinstance(skills, str):
                user.skills = [s.strip() for s in skills.split(",") if s.strip()]
            else:
                user.skills = [str(s).strip() for s in skills if str(s).strip()]
            rebuild_needed = True

        if rebuild_needed:
            self._rebuild_indices()

        self._save()
        return user.profile()

    # ---------- Part 2: Connections & Graph Queries ----------

    def relationship(self, user: str, other: str) -> str:
        """Determine relationship between two users: self, connected, sent, received, available."""
        user, other = user.strip().lower(), other.strip().lower()
        if user == other:
            return "self"
        if self.graph.has_edge(user, other):
            return "connected"
        if other in self.requests.outgoing(user):
            return "sent"
        if other in self.requests.incoming(user):
            return "received"
        return "available"

    def send_request(self, to_user: str) -> None:
        """Send connection request (directed edge). Push to receiver's FIFO queue."""
        me = self._require_login()
        to_user = self._require_user(to_user).username
        if to_user == me:
            raise EngineError("You cannot send a connection request to yourself.")
        if self.graph.has_edge(me, to_user):
            raise EngineError("You are already connected with this student.")
        if self.requests.is_pending(me, to_user):
            raise EngineError("A connection request is already pending.")

        self.requests.send(me, to_user)
        self.notifications.push(
            user=to_user,
            kind="request",
            message=f"@{me} sent you a connection request",
            actor=me,
        )

        # Record on Undo Stack
        self.action_stack.record(
            description=f"Sent connection request to @{to_user}",
            undo_fn=lambda: self.requests.cancel(me, to_user),
            redo_fn=lambda: self.requests.send(me, to_user),
        )
        self._save()

    def cancel_request(self, to_user: str) -> None:
        """Sender cancels outgoing connection request."""
        me = self._require_login()
        to_user = (to_user or "").strip().lower()
        if not self.requests.cancel(me, to_user):
            raise EngineError("No pending outgoing request found.")

        self.action_stack.record(
            description=f"Cancelled connection request to @{to_user}",
            undo_fn=lambda: self.requests.send(me, to_user),
            redo_fn=lambda: self.requests.cancel(me, to_user),
        )
        self._save()

    def accept_request(self, sender: str) -> None:
        """Receiver accepts connection request -> converts directed request to undirected graph edge."""
        me = self._require_login()
        sender = (sender or "").strip().lower()
        if not self.requests.accept(me, sender):
            raise EngineError("No incoming connection request from that student.")

        self.graph.add_edge(me, sender)
        self.notifications.push(
            user=sender,
            kind="request",
            message=f"@{me} accepted your connection request",
            actor=me,
        )

        self.action_stack.record(
            description=f"Accepted connection with @{sender}",
            undo_fn=lambda: (self.graph.remove_edge(me, sender), self.requests.send(sender, me)),
            redo_fn=lambda: (self.requests.accept(me, sender), self.graph.add_edge(me, sender)),
        )
        self._save()

    def reject_request(self, sender: str) -> None:
        """Receiver declines incoming request."""
        me = self._require_login()
        sender = (sender or "").strip().lower()
        if not self.requests.reject(me, sender):
            raise EngineError("No incoming connection request from that student.")

        self.action_stack.record(
            description=f"Declined request from @{sender}",
            undo_fn=lambda: self.requests.send(sender, me),
            redo_fn=lambda: self.requests.reject(me, sender),
        )
        self._save()

    def remove_connection(self, other: str) -> None:
        """Remove undirected edge between me and other."""
        me = self._require_login()
        other = self._require_user(other).username
        if not self.graph.has_edge(me, other):
            raise EngineError("You are not currently connected to that student.")

        self.graph.remove_edge(me, other)
        self.action_stack.record(
            description=f"Removed connection with @{other}",
            undo_fn=lambda: self.graph.add_edge(me, other),
            redo_fn=lambda: self.graph.remove_edge(me, other),
        )
        self._save()

    def my_connections(self, user: str | None = None) -> list[str]:
        """Return list of connected usernames."""
        target = user or self._require_login()
        return sorted(self.graph.neighbors(target))

    def incoming_requests(self, user: str | None = None) -> list[str]:
        target = user or self._require_login()
        return self.requests.incoming(target)

    def outgoing_requests(self, user: str | None = None) -> list[str]:
        target = user or self._require_login()
        return self.requests.outgoing(target)

    def mutual_connections(self, other: str, user: str | None = None) -> list[str]:
        """Compute mutual connections using Set Intersection."""
        target = user or self._require_login()
        other = self._require_user(other).username
        return sorted(self.graph.mutual(target, other))

    def people_you_may_know(self, limit: int = 5, user: str | None = None) -> list[tuple[str, float, int]]:
        """Rank non-connected friends-of-friends using Jaccard Similarity."""
        target = user or self._require_login()
        return self.graph.suggestions(target, limit)

    def degree_and_path(self, other: str, user: str | None = None) -> tuple[int | None, list[str] | None]:
        """Compute degree of connection and shortest chain of hops using BFS."""
        target = user or self._require_login()
        other = self._require_user(other).username
        path = self.graph.shortest_path(target, other)
        if path is None:
            return None, None
        return len(path) - 1, path

    # ---------- Part 3: Posts & Feed (K-Way Merge via Heap) ----------

    def create_post(self, text: str, image_path: str | None = None) -> Post:
        """Create a new post."""
        me = self._require_login()
        text = (text or "").strip()
        if not text and not image_path:
            raise EngineError("Post must contain text or an image attachment.")

        post = self.posts.create(author=me, text=text, image_path=image_path)

        self.action_stack.record(
            description=f"Created post #{post.id}",
            undo_fn=lambda: self.posts.delete(me, post.id),
            redo_fn=lambda: self.posts.restore(post),
        )
        self._save()
        return post

    def delete_post(self, post_id: int) -> None:
        """Delete user's own post with full Undo support."""
        me = self._require_login()
        post_id = self._to_int(post_id, "Post ID")
        deleted_post = self.posts.delete(author=me, post_id=post_id)
        if not deleted_post:
            raise EngineError("Post not found or you are not authorized to delete it.")

        self.action_stack.record(
            description=f"Deleted post #{post_id}",
            undo_fn=lambda: self.posts.restore(deleted_post),
            redo_fn=lambda: self.posts.delete(me, post_id),
        )
        self._save()

    def my_posts(self, user: str | None = None) -> list[Post]:
        target = user or self._require_login()
        return self.posts.of_user(target)

    def home_feed(self, limit: int = 30, user: str | None = None, tag: str | None = None) -> list[Post]:
        """Generate home feed by merging connections' chronological posts using a Min/Max Heap.

        Complexity: O(P log K) where K is connected authors and P is returned posts.
        """
        target = user or self._require_login()
        connected_authors = self.graph.neighbors(target) | {target}
        return self.posts.feed(connected_authors, limit, tag=tag)

    def trending_posts(self, limit: int = 10, user: str | None = None) -> list[Post]:
        """Retrieve highest-engagement posts among connections using a Max-Heap."""
        target = user or self._require_login()
        connected_authors = self.graph.neighbors(target) | {target}
        return self.posts.trending(connected_authors, limit)

    def campus_feed(self, limit: int = 40, tag: str | None = None) -> list[Post]:
        """All campus feed across all authors."""
        all_authors = list(self.graph.adj.keys())
        return self.posts.feed(all_authors, limit, tag=tag)

    # ---------- Enhancements: Likes, Reactions, & Bookmarks ----------

    def react_to_post(self, post_id: int, reaction_type: str = "like") -> tuple[bool, str]:
        """React to a post ('like', 'idea', 'rocket', 'applause'). Returns (is_new, type)."""
        me = self._require_login()
        post_id = self._to_int(post_id, "Post ID")
        post = self.posts.get(post_id)
        if not post:
            raise EngineError("Post not found.")

        is_new, r_type = self.posts.react(post_id, me, reaction_type)
        if is_new and post.author != me:
            emoji = {"like": "❤️", "idea": "💡", "rocket": "🚀", "applause": "👏"}.get(reaction_type, "👍")
            self.notifications.push(
                user=post.author,
                kind="like",
                message=f"@{me} reacted {emoji} to your post #{post_id}",
                actor=me,
                post_id=post_id,
            )
        self._save()
        return is_new, r_type

    def like_post(self, post_id: int) -> bool:
        """Like a post (Set O(1)). Returns True if newly liked."""
        is_new, _ = self.react_to_post(post_id, "like")
        return is_new

    def unlike_post(self, post_id: int) -> bool:
        """Unlike a post (Set discard O(1))."""
        me = self._require_login()
        post_id = self._to_int(post_id, "Post ID")
        post = self.posts.get(post_id)
        if not post:
            raise EngineError("Post not found.")

        was_liked = self.posts.unreact(post_id, me)
        if was_liked:
            self._save()
        return was_liked

    def toggle_bookmark(self, post_id: int) -> bool:
        """Toggle saving a post to student's private reading list (Set O(1))."""
        me = self._require_login()
        post_id = self._to_int(post_id, "Post ID")
        is_saved = self.posts.toggle_bookmark(me, post_id)
        self._save()
        return is_saved

    def is_bookmarked(self, post_id: int) -> bool:
        me = self.current_user
        if not me:
            return False
        return self.posts.is_bookmarked(me, post_id)

    def my_bookmarks(self) -> list[Post]:
        me = self._require_login()
        return self.posts.get_bookmarks(me)

    def add_comment(self, post_id: int, text: str, parent_id: int | None = None) -> Comment:
        """Add a comment or nested reply to an N-ary Comment Tree."""
        me = self._require_login()
        post_id = self._to_int(post_id, "Post ID")
        text = (text or "").strip()
        if not text:
            raise EngineError("Comment cannot be empty.")

        post = self.posts.get(post_id)
        if not post:
            raise EngineError("Post not found.")

        parent_node = None
        if parent_id is not None and str(parent_id).strip() != "":
            parent_id = self._to_int(parent_id, "Parent Comment ID")
            parent_node = self.posts._find_comment_dfs(post.comments, parent_id)
            if not parent_node:
                raise EngineError("Parent comment to reply to was not found.")
        else:
            parent_id = None

        comment = self.posts.add_comment(post_id, me, text, parent_id)
        if not comment:
            raise EngineError("Could not attach comment.")

        # Notify post author and parent comment author if different
        notify_users = set()
        if post.author != me:
            notify_users.add(post.author)
        if parent_node and parent_node.author != me:
            notify_users.add(parent_node.author)

        for recipient in notify_users:
            if parent_node and recipient == parent_node.author:
                msg = f"@{me} replied to your comment on post #{post_id}"
            else:
                msg = f"@{me} commented on your post #{post_id}"
            self.notifications.push(recipient, "comment", msg, actor=me, post_id=post_id)

        self._save()
        return comment

    # ---------- Enhancements: Notifications Queue ----------

    def my_notifications(self, user: str | None = None) -> list[Any]:
        target = user or self._require_login()
        return self.notifications.get_all(target)

    def unread_notification_count(self, user: str | None = None) -> int:
        target = user or self._require_login()
        return self.notifications.unread_count(target)

    def mark_notification_read(self, notif_id: int) -> bool:
        me = self._require_login()
        notif_id = self._to_int(notif_id, "Notification ID")
        res = self.notifications.mark_read(me, notif_id)
        if res:
            self._save()
        return res

    def mark_all_notifications_read(self) -> None:
        me = self._require_login()
        self.notifications.mark_all_read(me)
        self._save()

    # ---------- Enhancements: Groups & Communities ----------

    def create_group(self, name: str, description: str = "") -> Group:
        me = self._require_login()
        name = (name or "").strip()
        if not name:
            raise EngineError("Group name is required.")
        group = self.groups.create(name=name, owner=me, description=description)
        self._save()
        return group

    def delete_group(self, group_id: int) -> None:
        me = self._require_login()
        group_id = self._to_int(group_id, "Group ID")
        group = self.groups.groups.get(group_id)
        if not group:
            raise EngineError("Group not found.")
        if group.owner != me:
            raise EngineError("Only the group owner can delete this group.")

        self.groups.delete(group_id)
        self._save()

    def list_groups(self) -> list[Group]:
        return sorted(self.groups.groups.values(), key=lambda g: g.id)

    def my_groups(self, user: str | None = None) -> list[Group]:
        target = user or self._require_login()
        return self.groups.groups_of(target)

    def get_group(self, group_id: int) -> Group:
        group_id = self._to_int(group_id, "Group ID")
        group = self.groups.groups.get(group_id)
        if not group:
            raise EngineError("Group not found.")
        return group

    def join_group(self, group_id: int) -> None:
        me = self._require_login()
        group_id = self._to_int(group_id, "Group ID")
        if not self.groups.add(group_id, me):
            raise EngineError("You are already a member of this group.")
        self._save()

    def leave_group(self, group_id: int) -> None:
        me = self._require_login()
        group_id = self._to_int(group_id, "Group ID")
        group = self.get_group(group_id)
        if group.owner == me:
            raise EngineError("Group owner cannot leave the group. You can delete it instead.")
        if not self.groups.remove(group_id, me):
            raise EngineError("You are not a member of this group.")
        self._save()

    def post_to_group(
        self,
        group_id: int,
        text: str,
        image_path: str | None = None,
        reply_to: int | None = None,
    ) -> Any:
        me = self._require_login()
        group = self.get_group(group_id)
        if me not in group.members:
            raise EngineError("You must be a group member to post on the wall.")

        text = (text or "").strip()
        if not text and not image_path:
            raise EngineError("Message must contain text or an image.")

        if reply_to is not None and str(reply_to).strip() != "":
            reply_to = self._to_int(reply_to, "Reply message ID")
            if not self.groups.find_message(group.id, reply_to):
                raise EngineError("Message replied to was not found.")
        else:
            reply_to = None

        msg = self.groups.post(group.id, me, text, image_path, reply_to)
        # Notify members
        for member in group.members:
            if member != me:
                self.notifications.push(
                    member, "group",
                    f"@{me} posted in group '{group.name}'",
                    actor=me, group_id=group.id,
                )
        self._save()
        return msg

    def group_wall(self, group_id: int, limit: int = 50) -> list[Any]:
        return self.groups.wall(self._to_int(group_id, "Group ID"), limit)

    def communities(self, min_size: int = 1) -> list[list[str]]:
        """Compute student communities via Disjoint Set Union (DSU)."""
        return self.groups.communities(self.graph, min_size)

    def my_community(self, user: str | None = None) -> list[str] | None:
        target = user or self._require_login()
        return self.groups.community_of(target, self.graph)

    # ---------- Part 4: Prefix Search (Trie) & Skills Inverted Index ----------

    def search(self, prefix: str, limit: int = 10) -> list[dict[str, Any]]:
        """Prefix search using Trie with Stack DFS traversal."""
        prefix = (prefix or "").strip()
        if not prefix:
            return []

        usernames = self.trie.search_prefix(prefix, limit)
        profiles = []
        for uname in usernames:
            user = self.users.get(uname)
            if user:
                profiles.append(user.profile())
        return profiles

    def match_study_partners(self, skills: list[str] | None = None, limit: int = 10) -> list[dict[str, Any]]:
        """Skill-based recommendation using Inverted Index & Jaccard Similarity."""
        me = self.current_user
        if not skills and me:
            user = self.users.get(me)
            skills = user.skills if user else []

        if not skills:
            return []

        matches = self.skills_index.match_partners(skills, exclude_user=me, limit=limit)
        results = []
        for uname, score, shared in matches:
            u = self.users.get(uname)
            if u:
                prof = u.profile()
                prof["match_score"] = int(score * 100)
                prof["shared_skills"] = shared
                results.append(prof)
        return results

    def all_skills(self) -> list[tuple[str, int]]:
        return self.skills_index.all_skills()

    # ---------- Enhancement: Undo / Redo ----------

    def undo(self) -> str | None:
        """Pop and execute top action on the undo stack."""
        desc = self.action_stack.undo()
        if desc:
            self._save()
        return desc

    def redo(self) -> str | None:
        """Pop and execute top action on the redo stack."""
        desc = self.action_stack.redo()
        if desc:
            self._save()
        return desc

    def can_undo(self) -> bool:
        return self.action_stack.can_undo()

    def can_redo(self) -> bool:
        return self.action_stack.can_redo()

    def peek_undo(self) -> str | None:
        return self.action_stack.peek_undo()

    # ---------- Visual Graph Data ----------

    def get_visual_graph_data(self) -> dict[str, Any]:
        """Serializes the student graph with community colors for Canvas visualizer."""
        comms = self.communities(min_size=1)
        community_map = {}
        for cluster_id, cluster in enumerate(comms):
            for u in cluster:
                community_map[u] = cluster_id

        return self.graph.to_visual_data(
            current_user=self.current_user,
            community_map=community_map,
        )

    # ---------- System Stats & Algorithmic Infographics ----------

    def stats(self) -> dict[str, int]:
        total_edges = sum(len(neighbors) for neighbors in self.graph.adj.values()) // 2
        total_posts = len(self.posts.by_id)
        total_groups = len(self.groups.groups)
        return {
            "users": self.users.count(),
            "connections": total_edges,
            "posts": total_posts,
            "groups": total_groups,
            "communities": len(self.communities(min_size=1)),
        }

    def analytics_data(self) -> dict[str, Any]:
        """Compute real-time graph metrics and algorithmic infographics using pure DSA.

        Algorithms:
            - Graph Density & Degree Distribution (Hash Map)
            - Degree Centrality (Sorted list)
            - All-Pairs BFS Shortest Path Distribution (Queue)
            - Community Distribution (DSU / Union-Find)
            - Skill Frequency Spectrum (Inverted Index)
        """
        v_count = self.users.count()
        adj = self.graph.adj
        total_edges = sum(len(nbrs) for nbrs in adj.values()) // 2

        # 1. Density = 2|E| / (|V|(|V|-1))
        max_edges = (v_count * (v_count - 1)) / 2 if v_count > 1 else 1
        density = round((total_edges / max_edges) * 100, 1) if max_edges > 0 else 0.0

        # 2. Degree Centrality (Top hubs)
        degree_list = []
        degree_dist = {}
        for u, nbrs in adj.items():
            d = len(nbrs)
            u_obj = self.users.get(u)
            degree_list.append({
                "username": u,
                "name": u_obj.name if u_obj else u,
                "degree": d,
                "programme": u_obj.programme if u_obj else "Engineering",
            })
            degree_dist[d] = degree_dist.get(d, 0) + 1

        degree_list.sort(key=lambda x: -x["degree"])

        # 3. BFS Distance Distribution (1-hop, 2-hop, 3-hop, 4+ hop)
        path_dist = {"1st degree": 0, "2nd degree": 0, "3rd degree": 0, "4th+ degree": 0}
        total_pairs = 0
        total_hops = 0
        all_nodes = list(adj.keys())

        for i in range(len(all_nodes)):
            src = all_nodes[i]
            for j in range(i + 1, len(all_nodes)):
                dst = all_nodes[j]
                deg = self.graph.degree_of_connection(src, dst)
                if deg is not None and deg > 0:
                    total_pairs += 1
                    total_hops += deg
                    if deg == 1:
                        path_dist["1st degree"] += 1
                    elif deg == 2:
                        path_dist["2nd degree"] += 1
                    elif deg == 3:
                        path_dist["3rd degree"] += 1
                    else:
                        path_dist["4th+ degree"] += 1

        avg_path_length = round(total_hops / total_pairs, 2) if total_pairs > 0 else 0.0

        # 4. Community Distribution (DSU)
        comms = self.communities(min_size=1)
        comm_stats = []
        for idx, cluster in enumerate(comms):
            comm_stats.append({
                "id": idx + 1,
                "size": len(cluster),
                "members": cluster,
                "percentage": round((len(cluster) / v_count) * 100, 1) if v_count > 0 else 0.0,
            })

        # 5. Skills Distribution (Inverted Index)
        top_skills = self.skills_index.all_skills()[:10]

        return {
            "v_count": v_count,
            "e_count": total_edges,
            "density": density,
            "avg_degree": round((2 * total_edges) / v_count, 2) if v_count > 0 else 0.0,
            "avg_path_length": avg_path_length,
            "connected_pairs": total_pairs,
            "degree_leaders": degree_list[:5],
            "degree_distribution": sorted(degree_dist.items()),
            "path_distribution": path_dist,
            "communities": comm_stats,
            "top_skills": top_skills,
        }
