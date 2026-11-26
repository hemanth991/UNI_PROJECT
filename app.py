"""Chanakya Connect - Web Application.

A modern, responsive Flask web application for Chanakya University students.
Adheres strictly to separation of concerns: interface calls the in-memory core engine.
"""

import os
import re
import secrets
import time
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)

from core.engine import Engine, EngineError

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

app = Flask(
    __name__,
    static_folder=str(BASE_DIR / "static"),
    template_folder=str(BASE_DIR / "templates"),
)
app.config.update(
    SECRET_KEY=os.getenv("CAMPUS_SECRET") or secrets.token_hex(32),
    MAX_CONTENT_LENGTH=16 * 1024 * 1024,  # 16 MB max upload
)

# Initialize Core DSA Engine
DATA_FILE = BASE_DIR / "data.json"
engine = Engine(str(DATA_FILE))
app.jinja_env.globals["is_bookmarked_fn"] = engine.is_bookmarked


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.before_request
def check_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(24)

    # Exclude safe methods: GET, HEAD, OPTIONS
    if request.method in ("POST", "PUT", "DELETE"):
        token = request.form.get("csrf") or request.headers.get("X-CSRFToken")
        if not token or not secrets.compare_digest(token, session["csrf"]):
            if request.is_json:
                return jsonify({"error": "Invalid CSRF token"}), 400
            abort(400, "Invalid form token. Please reload the page.")


@app.context_processor
def inject_globals():
    user = session.get("user")
    if user:
        engine.current_user = user
        incoming = engine.incoming_requests(user)
        unread_notifs = engine.unread_notification_count(user)
        user_obj = engine.users.get(user)
        profile = user_obj.profile() if user_obj else None
    else:
        incoming = []
        unread_notifs = 0
        profile = None

    return {
        "csrf": session.get("csrf", ""),
        "me": user,
        "my_profile": profile,
        "incoming_count": len(incoming),
        "unread_notifications": unread_notifs,
        "can_undo": engine.can_undo(),
        "undo_text": engine.peek_undo(),
        "now": time.time(),
        "is_bookmarked_fn": engine.is_bookmarked,
    }


def start_session(username: str):
    session.clear()
    session["user"] = username
    engine.current_user = username
    session["csrf"] = secrets.token_hex(24)
    return redirect(url_for("home"))


# ---------- Authentication Routes ----------

@app.route("/login", methods=["GET", "POST"])
def login():
    # If user is logged in and not explicitly requesting switch account, take to home
    if session.get("user") and request.args.get("switch") != "1":
        return redirect(url_for("home"))

    form = request.form
    if request.method == "POST":
        username = form.get("username", "").strip().lower()
        password = form.get("password", "")
        try:
            engine.login(username, password)
            return start_session(username)
        except EngineError as error:
            flash(str(error), "error")

    # Render dedicated, authentic Chanakya University login page
    stats = engine.stats()
    return render_template("login.html", title="Student Login · Chanakya University", form=form, stats=stats)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if session.get("user") and request.args.get("switch") != "1":
        return redirect(url_for("home"))

    form = request.form
    if request.method == "POST":
        username = form.get("username", "").strip().lower()
        password = form.get("password", "")
        name = form.get("name", "").strip()
        programme = form.get("programme", "").strip()
        year = form.get("year", "2").strip()
        bio = form.get("bio", "").strip()
        skills = form.get("skills", "")

        try:
            if not re.fullmatch(r"[a-z0-9_]{3,24}", username):
                raise ValueError("Username must be 3-24 lowercase letters, numbers, or underscores.")
            if len(password) < 6:
                raise ValueError("Password must be at least 6 characters.")
            if not name:
                raise ValueError("Student full name is required.")

            engine.signup(
                username=username,
                password=password,
                name=name,
                programme=programme,
                year=year,
                bio=bio,
                skills=skills,
            )
            flash(f"Welcome to Chanakya Connect, {name}!")
            return start_session(username)
        except (ValueError, EngineError) as error:
            flash(str(error), "error")

    return render_template("signup.html", title="Student Registration · Chanakya University", form=form)


@app.post("/logout")
def logout():
    engine.logout()
    session.clear()
    flash("You have been signed out.")
    return redirect(url_for("login"))


# ---------- Feed & Posts Routes ----------

@app.get("/")
def home():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    feed_tab = request.args.get("tab", "feed")  # feed, trending, all, bookmarks
    discussion = request.args.get("discussion", type=int)
    tag = request.args.get("tag", "").strip() or None

    if feed_tab == "trending":
        posts = engine.trending_posts(limit=25, user=user)
    elif feed_tab == "all":
        posts = engine.campus_feed(limit=30, tag=tag)
    elif feed_tab == "bookmarks":
        posts = engine.my_bookmarks()
    else:
        # Default: K-Way Merge of connections' chronological posts via Heap
        posts = engine.home_feed(limit=30, user=user, tag=tag)

    suggestions = engine.people_you_may_know(limit=5, user=user)
    connection_count = len(engine.graph.neighbors(user))
    trending_topics = engine.all_skills()[:8]
    stats = engine.stats()

    return render_template(
        "feed.html",
        title="Campus Feed · Chanakya Connect",
        posts=posts,
        users=engine.users._users,
        feed_tab=feed_tab,
        current_tag=tag,
        suggestions=suggestions,
        connection_count=connection_count,
        trending_topics=trending_topics,
        stats=stats,
        open_discussion=discussion,
    )


@app.post("/posts")
def create_post():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    text = request.form.get("body", "").strip()
    image_file = request.files.get("image")
    image_rel_path = None

    if image_file and image_file.filename and allowed_file(image_file.filename):
        ext = image_file.filename.rsplit(".", 1)[1].lower()
        safe_name = f"{int(time.time() * 1000)}_{secrets.token_hex(4)}.{ext}"
        target_path = UPLOAD_DIR / safe_name
        image_file.save(target_path)
        image_rel_path = f"uploads/{safe_name}"

    if not text and not image_rel_path:
        flash("Your post must include text or an image attachment.", "error")
        return redirect(url_for("home"))

    try:
        engine.create_post(text=text, image_path=image_rel_path)
        flash("Update shared on campus feed!")
    except EngineError as error:
        flash(str(error), "error")

    return redirect(url_for("home"))


@app.post("/posts/<int:post_id>/delete")
def delete_post(post_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    try:
        engine.delete_post(post_id)
        flash(f"Post #{post_id} deleted. Click 'Undo' in the toast to restore.", "info")
    except EngineError as error:
        flash(str(error), "error")

    next_url = request.form.get("next") or url_for("home")
    return redirect(next_url)


@app.post("/posts/<int:post_id>/react")
def react_to_post(post_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    action = request.form.get("action", "like")
    reaction_type = request.form.get("reaction", "like")
    source = request.form.get("source", "feed")
    author = request.form.get("author", user)

    try:
        if action == "react":
            engine.react_to_post(post_id, reaction_type)
        elif action == "unlike" or action == "unreact":
            engine.unlike_post(post_id)
        elif action == "like":
            engine.react_to_post(post_id, "like")
        elif action == "comment":
            text = request.form.get("body", "").strip()
            parent_id = request.form.get("parent_id")
            if not text:
                flash("Comment cannot be empty.", "error")
            else:
                engine.add_comment(post_id=post_id, text=text, parent_id=parent_id)
    except EngineError as error:
        flash(str(error), "error")

    anchor = f"post-{post_id}"
    discussion = post_id if action == "comment" else None

    if source == "profile":
        return redirect(url_for("profile", username=author, discussion=discussion, _anchor=anchor))
    return redirect(url_for("home", discussion=discussion, _anchor=anchor))


@app.post("/posts/<int:post_id>/bookmark")
def toggle_bookmark(post_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    try:
        saved = engine.toggle_bookmark(post_id)
        flash("Saved to your reading list!" if saved else "Removed from reading list.")
    except EngineError as error:
        flash(str(error), "error")

    next_url = request.form.get("next") or request.referrer or url_for("home")
    return redirect(next_url)


# ---------- Network & Graph Routes ----------

@app.get("/network")
def connections():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    incoming = engine.incoming_requests(user)
    outgoing = engine.outgoing_requests(user)
    friends = engine.my_connections(user)
    suggestions = engine.people_you_may_know(limit=8, user=user)
    study_partners = engine.match_study_partners(limit=5)

    # Optional BFS search query
    query_target = request.args.get("find_path", "").strip().lower()
    bfs_result = None
    if query_target and query_target in engine.users._users and query_target != user:
        hops, path = engine.degree_and_path(query_target, user)
        bfs_result = {
            "target": query_target,
            "target_user": engine.users.get(query_target),
            "hops": hops,
            "path": path,
        }

    return render_template(
        "connections.html",
        title="Student Network · Chanakya Connect",
        users=engine.users._users,
        incoming=incoming,
        outgoing=outgoing,
        friends=friends,
        suggestions=suggestions,
        study_partners=study_partners,
        bfs_result=bfs_result,
        query_target=query_target,
    )


@app.get("/network/graph")
def visual_graph():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    stats = engine.stats()
    return render_template("graph.html", title="Interactive 2D Graph Visualizer", stats=stats)


@app.get("/api/graph")
def api_graph():
    user = session.get("user")
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(engine.get_visual_graph_data())


@app.post("/students/<username>/connection")
def connection_action(username: str):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    action = request.form.get("action")
    source = request.form.get("source", "profile")

    try:
        if action == "send":
            engine.send_request(username)
            flash(f"Connection request sent to @{username}.")
        elif action == "cancel":
            engine.cancel_request(username)
            flash(f"Cancelled request to @{username}.")
        elif action == "accept":
            engine.accept_request(username)
            flash(f"You and @{username} are now connected!")
        elif action == "reject":
            engine.reject_request(username)
            flash(f"Declined request from @{username}.")
        elif action == "remove":
            engine.remove_connection(username)
            flash(f"Connection with @{username} removed.")
        else:
            flash("Unknown connection action.", "error")
    except EngineError as error:
        flash(str(error), "error")

    if source == "network":
        return redirect(url_for("connections"))
    return redirect(url_for("profile", username=username))


# ---------- Student Profiles Routes ----------

@app.get("/students/<username>")
def profile(username: str):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    username = username.strip().lower()
    target_user = engine.users.get(username)
    if not target_user:
        abort(404, "Student profile not found.")

    is_own = (user == username)
    relationship = engine.relationship(user, username)

    # Compute BFS shortest path and degree of separation
    if not is_own:
        degree_num, path = engine.degree_and_path(username, user)
        mutual = engine.mutual_connections(username, user)
        if degree_num == 1:
            degree_label = "1st degree connection"
        elif degree_num == 2:
            degree_label = "2nd degree connection (friend of friend)"
        elif degree_num == 3:
            degree_label = "3rd degree connection"
        elif degree_num is not None:
            degree_label = f"{degree_num}th degree connection"
        else:
            degree_label = "Disconnected (No network path)"
    else:
        path = []
        degree_label = "Self"
        mutual = []

    posts = engine.my_posts(username)
    discussion = request.args.get("discussion", type=int)

    return render_template(
        "profile.html",
        title=f"{target_user.name} (@{username})",
        student=target_user,
        username=username,
        is_own=is_own,
        relationship=relationship,
        path=path,
        degree_label=degree_label,
        mutual=mutual,
        posts=posts,
        users=engine.users._users,
        open_discussion=discussion,
    )


@app.route("/profile/edit", methods=["GET", "POST"])
def edit_profile():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    current = engine.users.get(user)
    if request.method == "POST":
        form = request.form
        try:
            engine.edit_profile(
                name=form.get("name"),
                programme=form.get("programme"),
                year=form.get("year"),
                bio=form.get("bio"),
                skills=form.get("skills"),
            )
            flash("Profile updated successfully!")
            return redirect(url_for("profile", username=user))
        except (EngineError, ValueError) as error:
            flash(str(error), "error")

    return render_template("edit_profile.html", title="Edit Profile", user=current)


# ---------- Groups & Communities Routes ----------

@app.route("/groups", methods=["GET", "POST"])
def groups():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        try:
            grp = engine.create_group(name=name, description=description)
            flash(f"Group '{grp.name}' created!")
            return redirect(url_for("group_detail", group_id=grp.id))
        except EngineError as error:
            flash(str(error), "error")

    all_groups = engine.list_groups()
    my_groups = engine.my_groups(user)
    communities = engine.communities(min_size=2)
    my_community = engine.my_community(user)

    return render_template(
        "groups.html",
        title="Study Groups & Communities · Chanakya Connect",
        all_groups=all_groups,
        my_groups=my_groups,
        communities=communities,
        my_community=my_community,
        users=engine.users._users,
    )


@app.get("/groups/<int:group_id>")
def group_detail(group_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    try:
        group = engine.get_group(group_id)
    except EngineError:
        abort(404, "Group not found.")

    is_member = user in group.members
    is_owner = (user == group.owner)
    wall = engine.group_wall(group_id, limit=50)

    return render_template(
        "group_detail.html",
        title=f"{group.name} · Group",
        group=group,
        is_member=is_member,
        is_owner=is_owner,
        wall=wall,
        users=engine.users._users,
    )


@app.post("/groups/<int:group_id>/join")
def join_group(group_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    try:
        engine.join_group(group_id)
        flash("You joined the group!")
    except EngineError as error:
        flash(str(error), "error")

    return redirect(url_for("group_detail", group_id=group_id))


@app.post("/groups/<int:group_id>/leave")
def leave_group(group_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    try:
        engine.leave_group(group_id)
        flash("You left the group.")
    except EngineError as error:
        flash(str(error), "error")

    return redirect(url_for("groups"))


@app.post("/groups/<int:group_id>/delete")
def delete_group(group_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    try:
        engine.delete_group(group_id)
        flash("Group deleted.")
    except EngineError as error:
        flash(str(error), "error")

    return redirect(url_for("groups"))


@app.post("/groups/<int:group_id>/post")
def post_to_group(group_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    text = request.form.get("text", "").strip()
    reply_to = request.form.get("reply_to")
    image_file = request.files.get("image")
    image_rel_path = None

    if image_file and image_file.filename and allowed_file(image_file.filename):
        ext = image_file.filename.rsplit(".", 1)[1].lower()
        safe_name = f"grp_{int(time.time() * 1000)}_{secrets.token_hex(4)}.{ext}"
        target_path = UPLOAD_DIR / safe_name
        image_file.save(target_path)
        image_rel_path = f"uploads/{safe_name}"

    try:
        engine.post_to_group(group_id=group_id, text=text, image_path=image_rel_path, reply_to=reply_to)
    except EngineError as error:
        flash(str(error), "error")

    return redirect(url_for("group_detail", group_id=group_id))


# ---------- Creative Infographics & Analytics Dashboard ----------

@app.get("/analytics")
def analytics():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    analytics_info = engine.analytics_data()
    return render_template(
        "analytics.html",
        title="Network Analytics & Infographics · Chanakya Connect",
        analytics=analytics_info,
        users=engine.users._users,
    )


# ---------- Notifications Queue Routes ----------

@app.get("/notifications")
def notifications():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    filter_unread = request.args.get("unread") == "1"
    all_notifs = engine.my_notifications(user)
    if filter_unread:
        all_notifs = [n for n in all_notifs if not n.read]

    return render_template(
        "notifications.html",
        title="Notifications · Chanakya Connect",
        notifications=all_notifs,
        filter_unread=filter_unread,
        users=engine.users._users,
    )


@app.post("/notifications/<int:notif_id>/read")
def mark_notification_read(notif_id: int):
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    engine.mark_notification_read(notif_id)
    return redirect(url_for("notifications"))


@app.post("/notifications/read-all")
def mark_all_notifications_read():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    engine.mark_all_notifications_read()
    flash("All notifications marked as read.")
    return redirect(url_for("notifications"))


# ---------- Study Partners (Inverted Index) ----------

@app.get("/study-partners")
def study_partners():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    selected_skill = request.args.get("skill")
    all_skills = engine.all_skills()

    if selected_skill:
        usernames = engine.skills_index.find_by_skill(selected_skill)
        usernames.discard(user)
        partners = []
        for uname in usernames:
            u = engine.users.get(uname)
            if u:
                prof = u.profile()
                prof["match_score"] = 100
                prof["shared_skills"] = [selected_skill]
                partners.append(prof)
    else:
        partners = engine.match_study_partners(limit=15)

    return render_template(
        "study_partners.html",
        title="Study Partner Matcher · Chanakya Connect",
        partners=partners,
        all_skills=all_skills,
        selected_skill=selected_skill,
        users=engine.users._users,
    )


# ---------- Search & Autocomplete API (Trie) ----------

@app.get("/api/search")
def search_api():
    query = request.args.get("q", "").strip()[:50]
    matches = engine.search(query, limit=8)
    results = []
    for profile in matches:
        uname = profile["username"]
        results.append({
            "username": uname,
            "name": profile.get("name", uname),
            "programme": profile.get("programme", ""),
            "url": url_for("profile", username=uname),
        })
    return jsonify(results)


# ---------- Undo / Redo Routes (Action Stack) ----------

@app.post("/undo")
def undo_action():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    try:
        desc = engine.undo()
        if desc:
            flash(f"Undone: {desc}", "info")
        else:
            flash("Nothing to undo.", "info")
    except Exception as error:
        flash(f"Undo failed: {error}", "error")

    next_url = request.form.get("next") or request.referrer or url_for("home")
    return redirect(next_url)


@app.post("/redo")
def redo_action():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))

    try:
        desc = engine.redo()
        if desc:
            flash(f"Redone: {desc}", "info")
        else:
            flash("Nothing to redo.", "info")
    except Exception as error:
        flash(f"Redo failed: {error}", "error")

    next_url = request.form.get("next") or request.referrer or url_for("home")
    return redirect(next_url)


# ---------- Media Uploads Serving ----------

@app.get("/uploads/<path:filename>")
def uploaded_file(filename: str):
    return send_from_directory(str(UPLOAD_DIR), filename)


# ---------- Error Handlers ----------

@app.errorhandler(404)
def not_found(error):
    return render_template("base.html", title="Page Not Found", error_message="404: The requested resource was not found."), 404


@app.errorhandler(500)
def server_error(error):
    return render_template("base.html", title="Server Error", error_message="500: An unexpected error occurred. Please try again."), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
