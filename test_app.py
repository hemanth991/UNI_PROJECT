"""Automated Test Suite for Chanakya Connect Core DSA Engine and Web Endpoints."""

import os
import sys
import tempfile
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.engine import Engine
from app import app, engine as web_engine


def test_core_engine():
    print("Testing Core DSA Engine...")
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        db_path = tmp.name

    try:
        engine = Engine(db_path)

        # 1. Accounts & Hashing
        u1 = engine.signup("alice", "Password123", "Alice Smith", "CSAI", "2", "Bio 1", ["Python", "DSA"])
        u2 = engine.signup("bob", "Password123", "Bob Jones", "EECS", "2", "Bio 2", ["Python", "Circuits"])
        u3 = engine.signup("charlie", "Password123", "Charlie Brown", "CSAI", "2", "Bio 3", ["C++", "DSA"])
        assert engine.users.count() == 3, "User count mismatch"
        assert engine.login("alice", "Password123").username == "alice", "Login failed"
        print("  ✓ Accounts & PBKDF2 Hashing: PASS")

        # 2. Trie Autocomplete Search
        matches = engine.search("al")
        assert any(m["username"] == "alice" for m in matches), "Trie prefix search failed"
        matches_name = engine.search("smi")
        assert any(m["username"] == "alice" for m in matches_name), "Trie name search failed"
        print("  ✓ Trie Prefix Autocomplete (DFS Stack): PASS")

        # 3. Directed Requests (FIFO Queue) & Undirected Graph Edges
        engine.send_request("bob")  # alice -> bob
        assert "bob" in engine.outgoing_requests("alice"), "Outgoing request missing"
        assert "alice" in engine.incoming_requests("bob"), "Incoming request missing"

        engine.login("bob", "Password123")
        engine.accept_request("alice")
        assert engine.graph.has_edge("alice", "bob"), "Undirected edge missing after accept"

        # Connect bob and charlie
        engine.send_request("charlie")
        engine.login("charlie", "Password123")
        engine.accept_request("bob")
        assert engine.graph.has_edge("bob", "charlie"), "Edge bob-charlie missing"

        # 4. BFS Shortest Path & Degree
        degree, path = engine.degree_and_path("alice", "charlie")
        assert degree == 2, f"Expected 2 hops, got {degree}"
        assert path == ["charlie", "bob", "alice"] or path == ["alice", "bob", "charlie"], f"Unexpected BFS path {path}"
        print("  ✓ Graph Adjacency List & BFS Shortest Path: PASS")

        # 5. Jaccard Similarity Recommendation
        sugg = engine.people_you_may_know(limit=5, user="alice")
        assert any(s[0] == "charlie" for s in sugg), "Charlie should be suggested to Alice"
        print("  ✓ Jaccard Similarity Recommendation: PASS")

        # 6. Posts, Image attachments, K-Way Merge Feed (Heap), Trending (Max-Heap)
        engine.login("bob", "Password123")
        p_bob = engine.create_post("Bob's technical update")
        engine.login("charlie", "Password123")
        p_charlie = engine.create_post("Charlie's technical update")

        engine.login("alice", "Password123")
        feed = engine.home_feed(user="alice")
        assert any(p.id == p_bob.id for p in feed), "Bob's post should appear in Alice's feed"
        print("  ✓ K-Way Merge Feed (Min/Max Heap): PASS")

        # 7. Nested Comments Tree (DFS) & Likes Set
        engine.like_post(p_bob.id)
        assert "alice" in p_bob.likes, "Like set failed"
        c1 = engine.add_comment(p_bob.id, "Top level comment by Alice")
        c2 = engine.add_comment(p_bob.id, "Nested reply by Alice", parent_id=c1.id)
        assert p_bob.comment_count() == 2, f"Expected 2 total comments in tree, got {p_bob.comment_count()}"
        print("  ✓ Nested Comment Tree (N-ary Tree & DFS): PASS")

        # 8. Notifications Queue (FIFO)
        bob_notifs = engine.my_notifications("bob")
        assert len(bob_notifs) >= 2, "Bob should have like and comment notifications"
        assert engine.unread_notification_count("bob") >= 2, "Unread count mismatch"
        print("  ✓ Notifications Inbox (FIFO Queue): PASS")

        # 9. Disjoint Set Union (DSU) & Communities
        comms = engine.communities(min_size=2)
        assert len(comms) == 1, "Expected 1 community cluster"
        assert len(comms[0]) == 3, "Cluster should contain all 3 students"
        print("  ✓ Disjoint Set Union (DSU / Union-Find) Communities: PASS")

        # 10. Undo / Redo Action Stack
        deleted_id = p_bob.id
        engine.login("bob", "Password123")
        engine.delete_post(deleted_id)
        assert engine.posts.get(deleted_id) is None, "Post should be deleted"

        assert engine.can_undo(), "ActionStack should have undoable action"
        engine.undo()
        restored = engine.posts.get(deleted_id)
        assert restored is not None, "Post should be restored after undo"
        assert "alice" in restored.likes, "Restored post should keep its likes"
        assert restored.comment_count() == 2, "Restored post should keep its comment tree"
        print("  ✓ Undo / Redo (LIFO ActionStack): PASS")

        # 11. Inverted Index Skills Matcher
        matches = engine.match_study_partners(skills=["Python"], limit=5)
        assert len(matches) > 0, "Should match Python students"
        print("  ✓ Inverted Index Study Partner Matcher: PASS")

    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


def test_flask_web_app():
    print("\nTesting Flask Web App Routes...")
    client = app.test_client()

    # 1. Login page GET
    resp = client.get("/login")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    assert b"Chanakya Connect" in resp.data

    # 2. Search API (Trie)
    resp = client.get("/api/search?q=hemanth")
    assert resp.status_code == 200
    assert resp.is_json

    # 3. Visual Graph API
    with client.session_transaction() as sess:
        sess["user"] = "hemanth_cu_250"
        sess["csrf"] = "test_csrf_token"

    resp = client.get("/api/graph")
    assert resp.status_code == 200
    graph_json = resp.get_json()
    assert "nodes" in graph_json and "links" in graph_json
    print("  ✓ Visual Graph API: PASS")

    # 4. Feed page
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Campus Feed" in resp.data
    print("  ✓ Campus Feed GET: PASS")

    # 5. Network page
    resp = client.get("/network")
    assert resp.status_code == 200
    assert b"Student Network" in resp.data
    print("  ✓ Network Connections GET: PASS")

    # 6. Profile page (Shortest path BFS & degree verification)
    resp = client.get("/students/stormbreaker")
    assert resp.status_code == 200
    assert b"Network Distance" in resp.data
    print("  ✓ Profile & BFS Chain GET: PASS")

    # 7. Groups page
    resp = client.get("/groups")
    assert resp.status_code == 200
    assert b"Study Groups &amp; Communities" in resp.data or b"Study Groups" in resp.data
    print("  ✓ Study Groups GET: PASS")

    # 8. Visual Graph page
    resp = client.get("/network/graph")
    assert resp.status_code == 200
    assert b"networkCanvas" in resp.data
    print("  ✓ Network Visualizer Page GET: PASS")

    # 9. Signup page GET
    resp = client.get("/signup?switch=1")
    assert resp.status_code == 200
    assert b"Create Student Profile" in resp.data
    print("  ✓ Dedicated Signup Page GET: PASS")

    # 10. Analytics & Creative Infographics GET
    resp = client.get("/analytics")
    assert resp.status_code == 200
    assert b"Network Analytics &amp; Infographics" in resp.data or b"Analytics" in resp.data
    print("  ✓ Infographics & Analytics Dashboard GET: PASS")

    # 11. Post Reactions & Bookmarks Verification
    web_engine.current_user = "hemanth_cu_250"
    all_posts = web_engine.posts.all_posts()
    if all_posts:
        pid = all_posts[0].id
        # Toggle reaction
        is_new, r_type = web_engine.react_to_post(pid, "idea")
        assert r_type == "idea"
        # Verify bookmark toggle (idempotent state transition)
        initial = web_engine.is_bookmarked(pid)
        toggled = web_engine.toggle_bookmark(pid)
        assert toggled == (not initial)
        assert web_engine.is_bookmarked(pid) == (not initial)
        # Restore state
        restored = web_engine.toggle_bookmark(pid)
        assert restored == initial
        print("  ✓ Post Reactions (idea/rocket) & Bookmarks: PASS")


if __name__ == "__main__":
    test_core_engine()
    test_flask_web_app()
    print("\n=============================================")
    print("ALL TESTS PASSED WITH 100% SUCCESS!")
    print("=============================================\n")
