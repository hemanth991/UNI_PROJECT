"""Posts, image attachments, comment tree (N-ary tree), reactions set, and heaps.

Data Structures:
    - PostStore.by_user: dict[str, list[Post]] chronological list per author.
    - PostStore.by_id: dict[int, Post] hash table for O(1) post retrieval.
    - Post.likes: set[str] for O(1) duplicate-free like management.
    - Post.reactions: dict[str, str] mapping username -> reaction type ("like", "idea", "rocket", "applause").
    - Comment Tree: N-ary Tree where each Comment node contains a list of nested reply nodes.
      DFS recursion traverses the tree for display and engagement metrics.
    - Feed: K-Way Merge of chronological authors' posts using a Min/Max Priority Queue (Heap via heapq).
      Time Complexity: O(P log K) where K is number of authors and P is returned posts.
    - Trending: Max-Heap (via heapq) ranking posts by engagement score.
"""

import heapq
import re
import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Comment:
    """N-ary Tree node representing a comment or a nested reply."""
    id: int
    author: str
    text: str
    timestamp: float
    parent_id: int | None = None
    replies: list["Comment"] = field(default_factory=list)

    def count(self) -> int:
        """Calculate total comments in this subtree (this comment + all nested replies).

        Implemented via Depth-First Search (DFS) recursion.
        """
        total = 1
        for reply in self.replies:
            total += reply.count()
        return total

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "author": self.author,
            "text": self.text,
            "timestamp": self.timestamp,
            "parent_id": self.parent_id,
            "replies": [reply.to_dict() for reply in self.replies],
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Comment":
        return Comment(
            id=data["id"],
            author=data["author"],
            text=data.get("text", data.get("body", "")),
            timestamp=data.get("timestamp", time.time()),
            parent_id=data.get("parent_id"),
            replies=[Comment.from_dict(r) for r in data.get("replies", [])],
        )


@dataclass
class Post:
    id: int
    author: str
    text: str
    timestamp: float
    image_path: str | None = None
    likes: set[str] = field(default_factory=set)
    reactions: dict[str, str] = field(default_factory=dict)  # username -> reaction ("like", "idea", "rocket", "applause")
    tags: list[str] = field(default_factory=list)
    comments: list[Comment] = field(default_factory=list)

    def comment_count(self) -> int:
        """Total comments and nested replies on this post."""
        return sum(comment.count() for comment in self.comments)

    def engagement(self) -> float:
        """Engagement score for trending heap ranking: reactions + 1.5 * comments."""
        total_reactions = max(len(self.likes), len(self.reactions))
        return total_reactions + 1.5 * self.comment_count()

    def extract_tags(self) -> list[str]:
        """Extract hashtags from text (e.g. #Robotics, #Circuits, #AI)."""
        return [t.lower() for t in re.findall(r"#([A-Za-z0-9_]+)", self.text)]

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "author": self.author,
            "text": self.text,
            "timestamp": self.timestamp,
            "image_path": self.image_path,
            "likes": sorted(self.likes),
            "reactions": self.reactions,
            "tags": self.tags or self.extract_tags(),
            "comments": [comment.to_dict() for comment in self.comments],
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Post":
        text = data.get("text", data.get("body", ""))
        ts = data.get("timestamp")
        if ts is None:
            ts = time.time()

        raw_comments = data.get("comments", [])
        parsed_comments = []
        for c in raw_comments:
            if isinstance(c, dict):
                if "user" in c and "author" not in c:
                    c["author"] = c["user"]
                if "body" in c and "text" not in c:
                    c["text"] = c["body"]
                parsed_comments.append(Comment.from_dict(c))

        likes_set = set(data.get("likes", []))
        reactions_dict = dict(data.get("reactions", {}))
        # Ensure likes and reactions stay synchronized
        for u in likes_set:
            if u not in reactions_dict:
                reactions_dict[u] = "like"
        for u in reactions_dict:
            likes_set.add(u)

        tags = data.get("tags")
        if not tags:
            tags = [t.lower() for t in re.findall(r"#([A-Za-z0-9_]+)", text)]

        return Post(
            id=data["id"],
            author=data["author"],
            text=text,
            timestamp=float(ts),
            image_path=data.get("image_path"),
            likes=likes_set,
            reactions=reactions_dict,
            tags=tags,
            comments=parsed_comments,
        )


class PostStore:
    def __init__(self):
        # author -> list of Post instances in chronological order (oldest first)
        self.by_user: dict[str, list[Post]] = {}
        # post_id -> Post (Hash Table for O(1) lookup)
        self.by_id: dict[int, Post] = {}
        # bookmarks: username -> set of post_ids (Hash Set)
        self.bookmarks: dict[str, set[int]] = {}
        self._next_id = 1
        self._next_comment_id = 1

    def all_posts(self) -> list[Post]:
        """Return all posts across all users in O(N) time."""
        return list(self.by_id.values())

    def create(self, author: str, text: str, image_path: str | None = None) -> Post:
        """Create and index a new post in O(1) time."""
        author = author.strip().lower()
        tags = [t.lower() for t in re.findall(r"#([A-Za-z0-9_]+)", text)]
        post = Post(
            id=self._next_id,
            author=author,
            text=text.strip(),
            timestamp=time.time(),
            image_path=image_path,
            tags=tags,
        )
        self._next_id += 1
        self.by_user.setdefault(author, []).append(post)
        self.by_id[post.id] = post
        return post

    def delete(self, author: str, post_id: int) -> Post | None:
        """Delete a post from author's list and hash table.

        Returns the deleted Post instance so it can be pushed onto the Undo Stack!
        """
        author = author.strip().lower()
        posts = self.by_user.get(author, [])
        for i, post in enumerate(posts):
            if post.id == post_id:
                deleted = posts.pop(i)
                self.by_id.pop(post_id, None)
                # Remove from all bookmarks
                for b_set in self.bookmarks.values():
                    b_set.discard(post_id)
                return deleted
        return None

    def restore(self, post: Post) -> None:
        """Re-insert a previously deleted post (Used by Undo ActionStack)."""
        author = post.author.strip().lower()
        posts = self.by_user.setdefault(author, [])
        inserted = False
        for i, existing in enumerate(posts):
            if existing.timestamp > post.timestamp:
                posts.insert(i, post)
                inserted = True
                break
        if not inserted:
            posts.append(post)

        self.by_id[post.id] = post
        if post.id >= self._next_id:
            self._next_id = post.id + 1

    def get(self, post_id: int) -> Post | None:
        """O(1) lookup via Hash Table."""
        return self.by_id.get(post_id)

    def of_user(self, user: str) -> list[Post]:
        """Return user's posts, newest first."""
        return list(reversed(self.by_user.get(user.strip().lower(), [])))

    def feed(self, authors: set[str] | list[str], limit: int = 30, tag: str | None = None) -> list[Post]:
        """K-Way Merge of chronological authors' posts using a Min/Max Priority Queue (Heap).

        Instead of sorting all posts across all authors O(N log N), we maintain a
        heap of size K (one entry per author).
        Time Complexity: O(P log K) where K = len(authors) and P = returned posts.
        """
        heap: list[tuple[float, str, int]] = []

        for author in authors:
            posts = self.by_user.get(author)
            if posts:
                idx = len(posts) - 1
                heapq.heappush(heap, (-posts[idx].timestamp, author, idx))

        result: list[Post] = []
        target_tag = tag.lower().strip() if tag else None

        while heap and len(result) < limit:
            _, author, idx = heapq.heappop(heap)
            candidate_post = self.by_user[author][idx]

            if not target_tag or (target_tag in candidate_post.tags or target_tag in candidate_post.text.lower()):
                result.append(candidate_post)

            if idx > 0:
                prev_idx = idx - 1
                heapq.heappush(
                    heap,
                    (-self.by_user[author][prev_idx].timestamp, author, prev_idx),
                )

        return result

    def trending(self, authors: set[str] | list[str], limit: int = 10) -> list[Post]:
        """Retrieve highest-engagement posts among given authors using a Max-Heap.

        Time Complexity: O(N_posts + T log N_posts)
        """
        heap: list[tuple[float, float, int, Post]] = []

        for author in authors:
            for post in self.by_user.get(author, []):
                heapq.heappush(
                    heap,
                    (-post.engagement(), -post.timestamp, post.id, post),
                )

        top_posts: list[Post] = []
        while heap and len(top_posts) < limit:
            _, _, _, post = heapq.heappop(heap)
            top_posts.append(post)

        return top_posts

    # ---------- Reactions & Likes ----------

    def react(self, post_id: int, username: str, reaction_type: str = "like") -> tuple[bool, str]:
        """Add or change reaction on a post. Returns (is_new, reaction_type)."""
        post = self.get(post_id)
        if post is None:
            return False, ""
        username = username.strip().lower()
        is_new = username not in post.reactions
        post.reactions[username] = reaction_type
        post.likes.add(username)
        return is_new, reaction_type

    def unreact(self, post_id: int, username: str) -> bool:
        """Remove reaction from post."""
        post = self.get(post_id)
        if post is None:
            return False
        username = username.strip().lower()
        was_present = username in post.reactions or username in post.likes
        post.reactions.pop(username, None)
        post.likes.discard(username)
        return was_present

    # Backward compatibility
    def like(self, post_id: int, username: str) -> bool:
        is_new, _ = self.react(post_id, username, "like")
        return is_new

    def unlike(self, post_id: int, username: str) -> bool:
        return self.unreact(post_id, username)

    # ---------- Bookmarks (Hash Set per user) ----------

    def toggle_bookmark(self, username: str, post_id: int) -> bool:
        """Toggle saving a post to private bookmarks set. Returns True if now bookmarked."""
        username = username.strip().lower()
        if post_id not in self.by_id:
            return False
        b_set = self.bookmarks.setdefault(username, set())
        if post_id in b_set:
            b_set.remove(post_id)
            return False
        else:
            b_set.add(post_id)
            return True

    def is_bookmarked(self, username: str, post_id: int) -> bool:
        return post_id in self.bookmarks.get(username.strip().lower(), set())

    def get_bookmarks(self, username: str) -> list[Post]:
        username = username.strip().lower()
        post_ids = self.bookmarks.get(username, set())
        posts = [self.by_id[pid] for pid in post_ids if pid in self.by_id]
        posts.sort(key=lambda p: -p.timestamp)
        return posts

    # ---------- Comment Tree (DFS Traversal) ----------

    def _find_comment_dfs(self, comments: list[Comment], target_id: int) -> Comment | None:
        """Search for a comment node in an N-ary tree using Depth-First Search (DFS)."""
        for comment in comments:
            if comment.id == target_id:
                return comment
            found = self._find_comment_dfs(comment.replies, target_id)
            if found is not None:
                return found
        return None

    def add_comment(self, post_id: int, author: str, text: str, parent_id: int | None = None) -> Comment | None:
        """Add a top-level comment or a nested reply to a specific comment node."""
        post = self.get(post_id)
        if post is None:
            return None

        comment = Comment(
            id=self._next_comment_id,
            author=author.strip().lower(),
            text=text.strip(),
            timestamp=time.time(),
            parent_id=parent_id,
        )
        self._next_comment_id += 1

        if parent_id is None:
            post.comments.append(comment)
            return comment

        parent_node = self._find_comment_dfs(post.comments, parent_id)
        if parent_node is None:
            return None

        parent_node.replies.append(comment)
        return comment

    # ---------- Persistence Helpers ----------

    def to_dict(self) -> dict[str, Any]:
        return {
            "next_id": self._next_id,
            "next_comment_id": self._next_comment_id,
            "posts": {
                user: [post.to_dict() for post in posts]
                for user, posts in sorted(self.by_user.items())
            },
            "bookmarks": {
                user: sorted(b_set) for user, b_set in sorted(self.bookmarks.items()) if b_set
            },
        }

    def load(self, data: dict[str, Any]) -> None:
        self._next_id = data.get("next_id", 1)
        self._next_comment_id = data.get("next_comment_id", 1)
        self.by_user.clear()
        self.by_id.clear()
        self.bookmarks.clear()

        posts_data = data.get("posts", data) if isinstance(data, dict) else {}

        for user, post_list in posts_data.items():
            if not isinstance(post_list, list):
                continue
            loaded_posts = []
            for item in post_list:
                if "author" not in item:
                    item["author"] = user
                post = Post.from_dict(item)
                loaded_posts.append(post)
                self.by_id[post.id] = post
                self._update_next_comment_id(post.comments)
                if post.id >= self._next_id:
                    self._next_id = post.id + 1
            self.by_user[user] = loaded_posts

        # Load bookmarks
        bookmarks_data = data.get("bookmarks", {})
        if isinstance(bookmarks_data, dict):
            for u, pids in bookmarks_data.items():
                self.bookmarks[u] = set(pids)

    def _update_next_comment_id(self, comments: list[Comment]) -> None:
        for c in comments:
            if c.id >= self._next_comment_id:
                self._next_comment_id = c.id + 1
            self._update_next_comment_id(c.replies)


# Module-level convenience functions
def k_way_feed_merge(post_store: PostStore, authors: set[str] | list[str], limit: int = 50, tag: str | None = None) -> list[Post]:
    return post_store.feed_k_way_merge(authors, limit=limit, tag=tag)

def trending_posts(post_store: PostStore, authors: set[str] | list[str], limit: int = 10) -> list[Post]:
    return post_store.trending(authors, limit=limit)
