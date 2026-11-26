"""Interactive Console Menu Interface for Chanakya Connect.

Demonstrates complete separation of concerns:
Calls the exact same Core Engine methods used by the Flask Web Application.
"""

import sys
import time
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.engine import Engine, EngineError


def format_time(ts: float) -> str:
    return time.strftime("%d-%m-%Y %H:%M", time.localtime(ts))


def print_banner(text: str) -> None:
    line = "=" * max(44, len(text) + 6)
    print(f"\n{line}\n   {text}\n{line}")


def display_profile(p: dict) -> None:
    print("\n" + "-" * 40)
    print(f"Name:       {p.get('name') or 'N/A'} (@{p['username']})")
    print(f"Programme:  {p.get('programme') or 'N/A'} (Year {p.get('year') or 'N/A'})")
    print(f"Bio:        {p.get('bio') or 'N/A'}")
    skills_str = ", ".join(p.get("skills", [])) if p.get("skills") else "None"
    print(f"Skills:     {skills_str}")
    print("-" * 40)


def display_comment_tree(comments: list, level: int = 0) -> None:
    """Recursive DFS traversal to display N-ary comment tree."""
    for c in comments:
        indent = "    " * level
        print(f"{indent}↳ [#{c.id}] @{c.author} ({format_time(c.timestamp)}):")
        print(f"{indent}  \"{c.text}\"")
        if c.replies:
            display_comment_tree(c.replies, level + 1)


def display_post(post, show_comments: bool = True) -> None:
    print(f"\n[Post #{post.id}] @{post.author} · {format_time(post.timestamp)}")
    print(f"  {post.text}")
    if post.image_path:
        print(f"  [Attached Image: {post.image_path}]")
    print(f"  Likes: {len(post.likes)} ({', '.join('@' + u for u in post.likes) if post.likes else 'none'}) | Total Comments: {post.comment_count()}")
    if show_comments and post.comments:
        print("  Discussion Thread:")
        display_comment_tree(post.comments, level=1)


def user_menu(engine: Engine) -> None:
    me = engine.current_user
    while engine.current_user:
        unreads = engine.unread_notification_count(me)
        badge = f" ({unreads} unread)" if unreads > 0 else ""

        print_banner(f"CHANAKYA CONNECT - Logged in as @{me}")
        print("1. View Campus Feed (K-Way Merge Heap)")
        print("2. View Trending Posts (Max-Heap)")
        print("3. Publish an Update")
        print("4. Network & Connections (Graph & BFS)")
        print("5. Search Students (Prefix Trie)")
        print("6. Study Groups & Communities (DSU / BFS)")
        print(f"7. Notifications Inbox{badge}")
        print("8. Match Study Partners (Inverted Index)")
        print("9. My Profile & Edit")
        print("10. Undo Last Action (Action Stack)")
        print("0. Log Out")

        choice = input("\nSelect an option [0-10]: ").strip()

        try:
            if choice == "1":
                posts = engine.home_feed(limit=15)
                print_banner("CAMPUS FEED (Connections Heap Merge)")
                if not posts:
                    print("No posts from your connections yet.")
                for p in posts:
                    display_post(p, show_comments=True)
                    print("-" * 40)

            elif choice == "2":
                posts = engine.trending_posts(limit=5)
                print_banner("🔥 TRENDING POSTS (Max-Heap by Engagement)")
                for p in posts:
                    display_post(p, show_comments=False)
                    print(f"  Score: {p.engagement():.1f} ({len(p.likes)} likes + {p.comment_count()} comments)")
                    print("-" * 40)

            elif choice == "3":
                text = input("\nEnter post text: ").strip()
                if text:
                    post = engine.create_post(text)
                    print(f"✓ Post #{post.id} published successfully!")

            elif choice == "4":
                network_menu(engine)

            elif choice == "5":
                prefix = input("\nEnter name or username prefix to search (Trie): ").strip()
                results = engine.search(prefix, limit=8)
                print(f"\n--- Trie Autocomplete Matches for '{prefix}' ---")
                if not results:
                    print("No matching students found.")
                for r in results:
                    print(f"• @{r['username']} - {r.get('name')} ({r.get('programme')})")

            elif choice == "6":
                groups_menu(engine)

            elif choice == "7":
                notifs = engine.my_notifications()
                print_banner("NOTIFICATIONS INBOX (FIFO Queue)")
                if not notifs:
                    print("No notifications in queue.")
                for n in notifs:
                    status = "[UNREAD]" if not n.read else "[READ]"
                    print(f"• {status} #{n.id} [{n.kind.upper()}]: {n.message} ({format_time(n.timestamp)})")
                if notifs:
                    sub = input("\nMark all as read? (y/n): ").strip().lower()
                    if sub == "y":
                        engine.mark_all_notifications_read()
                        print("✓ All marked as read.")

            elif choice == "8":
                print_banner("STUDY PARTNER FINDER (Skills Inverted Index)")
                user_obj = engine.users.get(me)
                print(f"Your indexed skills: {', '.join(user_obj.skills) if user_obj and user_obj.skills else 'None'}")
                matches = engine.match_study_partners(limit=5)
                if not matches:
                    print("No matches found yet. Add more skills to your profile!")
                for m in matches:
                    print(f"• @{m['username']} - {m['name']} | Match: {m['match_score']}% | Shared: {', '.join(m.get('shared_skills', []))}")

            elif choice == "9":
                user_obj = engine.users.get(me)
                if user_obj:
                    display_profile(user_obj.profile())
                sub = input("Edit profile? (y/n): ").strip().lower()
                if sub == "y":
                    name = input(f"Full name [{user_obj.name}]: ").strip() or None
                    prog = input(f"Programme [{user_obj.programme}]: ").strip() or None
                    year = input(f"Year [{user_obj.year}]: ").strip() or None
                    bio = input(f"Bio [{user_obj.bio}]: ").strip() or None
                    skills = input("Skills (comma-separated): ").strip() or None
                    engine.edit_profile(name=name, programme=prog, year=year, bio=bio, skills=skills)
                    print("✓ Profile updated and re-indexed in Trie!")

            elif choice == "10":
                if engine.can_undo():
                    desc = engine.undo()
                    print(f"✓ Undone: {desc}")
                else:
                    print("Nothing on the Undo Stack to undo.")

            elif choice == "0":
                engine.logout()
                print("\nLogged out successfully.")
                break

        except EngineError as err:
            print(f"\n[Error]: {err}")
        except Exception as ex:
            print(f"\n[Unexpected Error]: {ex}")


def network_menu(engine: Engine) -> None:
    me = engine.current_user
    while True:
        incoming = engine.incoming_requests()
        outgoing = engine.outgoing_requests()
        friends = engine.my_connections()

        print_banner(f"NETWORK - Connections: {len(friends)} | Incoming: {len(incoming)}")
        print("1. View Current Connections (Adjacency List)")
        print("2. View Incoming Requests (Accept / Decline)")
        print("3. Send Connection Request (Directed Edge)")
        print("4. Find Shortest Path to Student (BFS)")
        print("5. People You May Know (Jaccard Similarity)")
        print("0. Back to Main Menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            print("\n--- Accepted Connections (Undirected Edges) ---")
            for f in friends:
                u = engine.users.get(f)
                mutual = engine.mutual_connections(f)
                print(f"• @{f} ({u.name if u else 'N/A'}) - {len(mutual)} mutual connections")
            if not friends:
                print("No connections yet.")

        elif choice == "2":
            print("\n--- Incoming Connection Requests (FIFO Queue) ---")
            for sender in incoming:
                u = engine.users.get(sender)
                print(f"• @{sender} ({u.name if u else 'N/A'})")
            if incoming:
                act = input("\nAction: [A]ccept, [D]ecline, or [B]ack: ").strip().lower()
                if act in ("a", "d"):
                    target = input("Enter username: ").strip().lower()
                    if act == "a":
                        engine.accept_request(target)
                        print(f"✓ Connected with @{target}!")
                    else:
                        engine.reject_request(target)
                        print(f"✓ Declined request from @{target}.")

        elif choice == "3":
            target = input("Enter student username to connect with: ").strip().lower()
            try:
                engine.send_request(target)
                print(f"✓ Connection request sent to @{target}!")
            except EngineError as err:
                print(f"[Error]: {err}")

        elif choice == "4":
            target = input("Enter destination student username: ").strip().lower()
            try:
                hops, path = engine.degree_and_path(target)
                if path:
                    print(f"\n✓ Shortest Path Found using Breadth-First Search (BFS):")
                    print(f"  Hops: {hops} (Degree: {hops}th degree)")
                    print(f"  Chain: {' ➔ '.join('@' + node for node in path)}")
                else:
                    print(f"No connection chain exists between @{me} and @{target}.")
            except EngineError as err:
                print(f"[Error]: {err}")

        elif choice == "5":
            suggestions = engine.people_you_may_know(limit=6)
            print("\n--- People You May Know (Ranked by Jaccard Coefficient) ---")
            for cand, score, mutual_cnt in suggestions:
                u = engine.users.get(cand)
                print(f"• @{cand} ({u.name if u else 'N/A'}): Jaccard Score = {score:.3f} | Mutual Friends = {mutual_cnt}")
            if not suggestions:
                print("No recommendations available.")

        elif choice == "0":
            break


def groups_menu(engine: Engine) -> None:
    while True:
        all_groups = engine.list_groups()
        print_banner("STUDY GROUPS & GRAPH COMMUNITIES")
        print("1. List All Study Groups")
        print("2. Create New Study Group")
        print("3. View Graph Community Clusters (DSU / BFS)")
        print("0. Back to Main Menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            for g in all_groups:
                print(f"• [Group #{g.id}] {g.name} (Owner: @{g.owner}, Members: {len(g.members)})")
                print(f"  Desc: {g.description or 'N/A'}")
        elif choice == "2":
            name = input("Group Name: ").strip()
            desc = input("Description: ").strip()
            if name:
                grp = engine.create_group(name, desc)
                print(f"✓ Group '{grp.name}' created with ID #{grp.id}!")
        elif choice == "3":
            comms = engine.communities(min_size=1)
            print(f"\n--- Detected Connected Components / DSU Clusters ({len(comms)}) ---")
            for i, c in enumerate(comms, 1):
                print(f"Cluster #{i} ({len(c)} students): {', '.join('@' + u for u in c)}")
        elif choice == "0":
            break


def run() -> None:
    db_file = PROJECT_ROOT / "data.json"
    engine = Engine(str(db_file))

    while True:
        print_banner("CHANAKYA CONNECT - CONSOLE INTERFACE")
        print("1. Log In")
        print("2. Sign Up")
        print("3. Seed Demo Data (10 students, graph, posts, groups)")
        print("0. Exit")

        choice = input("\nChoose an option [0-3]: ").strip()

        if choice == "1":
            uname = input("Username: ").strip().lower()
            pw = input("Password: ").strip()
            try:
                engine.login(uname, pw)
                print(f"\nWelcome back, @{uname}!")
                user_menu(engine)
            except EngineError as err:
                print(f"\n[Login Failed]: {err}")

        elif choice == "2":
            uname = input("Choose Username: ").strip().lower()
            pw = input("Choose Password (min 6 chars): ").strip()
            name = input("Full Name: ").strip()
            prog = input("Programme: ").strip()
            year = input("Year (1-4): ").strip()
            bio = input("Bio: ").strip()
            skills = input("Skills (comma-separated): ").strip()
            try:
                engine.signup(uname, pw, name, prog, year, bio, skills)
                print(f"\n✓ Account created! Logged in as @{uname}.")
                engine.login(uname, pw)
                user_menu(engine)
            except (EngineError, ValueError) as err:
                print(f"\n[Signup Failed]: {err}")

        elif choice == "3":
            from seed_demo import seed_demo
            seed_demo(str(db_file), overwrite=True)
            engine = Engine(str(db_file))
            print("✓ Demo data reloaded into memory.")

        elif choice == "0":
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    run()
