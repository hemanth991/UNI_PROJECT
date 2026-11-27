# Chanakya Connect 🎓
### High-Performance Student Networking Platform
**Chanakya University, Bangalore · School of Engineering**  
**III Semester B.Tech. (2026-27) · Formative Assessment: Mini-Project**  
**Course:** Data Structures and Algorithms  
**Faculty Evaluator:** Nitish Hegde  

---

## 🌟 Overview & Highlights

**Chanakya Connect** is an academic networking platform designed for university students to share project updates, technical ideas, collaborate on hardware and software prototypes, and discover classmates through graph-theoretic network analysis.

The system is engineered with **strict separation of concerns**:
- **Core Engine (`core/`):** 100% in-memory data structures and algorithms (Graph, Trie, Heaps, N-ary Tree, Queues, Disjoint Set Union, Dual Stacks, Inverted Index).
- **Dual Interfaces:**
  1. **Modern Web UI (Flask):** Modern, responsive web interface with live Trie autocomplete search, threaded discussions, image attachments, and an interactive **2D HTML5 Canvas Graph Visualizer**.
  2. **Console CLI (`ui/console.py`):** Interactive terminal menu for faculty demonstration and viva defense, calling the exact same core engine methods.
- **Persistence (`core/storage.py`):** Atomic JSON file snapshots (`.tmp` write and `os.replace` with Windows retry locks). In strict adherence to problem constraints, **storage only retains state across restarts; all graph algorithms, traversals, rankings, and feed merges run strictly in memory.**

---

## 📊 Complete Data Structure & Algorithm (DSA) Syllabus Mapping

| Feature | Syllabus Requirement | Core Data Structure & Algorithm | Time Complexity | Space Complexity |
|---|---|---|---|---|
| **User Authentication & Profiles** | **Part 1:** Unique accounts, hashed passwords, public profiles | **Hash Table** (`dict[str, User]`) + **PBKDF2-HMAC-SHA256** with individual 16-byte random salt (300,000 iterations) | Lookup: $O(1)$<br>Insert: $O(1)$ | $O(V)$ |
| **Network Graph** | **Part 2:** $G(V, E)$, undirected edges, no self/multi edges | **Adjacency List** (`dict[str, set[str]]`) mapping each student node to a hash set of neighbor nodes | Edge check: $O(1)$<br>Add edge: $O(1)$ | $O(V + E)$ |
| **Degree & Shortest Connection Chain** | **Part 2:** 1st, 2nd, 3rd degree & shortest chain | **Breadth-First Search (BFS)** using a **FIFO Queue** (`collections.deque`) with predecessor tracking map | $O(V + E)$ | $O(V)$ |
| **Mutual Connections** | **Part 2:** View mutual connections with another user | **Set Intersection** ($\text{neighbors}(u) \cap \text{neighbors}(v)$) | $O(\min(d(u), d(v)))$ | $O(\min(d(u), d(v)))$ |
| **People You May Know** | **Part 2:** Ranked connection recommendations | **Jaccard Similarity Coefficient** over 2-hop neighborhoods: $J(u, v) = \frac{\|N(u) \cap N(v)\|}{\|N(u) \cup N(v)\|}$ | $O(d(u) \times d_{\text{avg}})$ | $O(V)$ |
| **Connection Requests** | **Part 2:** Send, accept, reject, cancel requests | **Directed Edges** stored in a **FIFO Queue** (`collections.deque`) per recipient | Enqueue: $O(1)$<br>Dequeue: $O(1)$ | $O(R)$ |
| **Chronological Feed Merge** | **Part 3:** Home feed from connections (newest first) | **$K$-Way Merge** using a **Priority Queue (Min/Max Heap via `heapq`)** | $O(P \log K)$ ($K = \text{friends}$, $P = \text{posts}$) | $O(K)$ |
| **Live Autocomplete Search** | **Part 4:** Search by name/username with prefix suggestions | **Trie (Prefix Tree)** with **DFS Stack Traversal** down prefix subtrees | Search prefix: $O(L)$<br>Collect $M$ matches: $O(M)$ | $O(\Sigma \cdot L)$ |
| **Data Persistence** | **Part 5:** Survive restart; computations purely in-memory | **Atomic JSON snapshot** (`.tmp` + `os.replace`); zero database queries | Load: $O(N)$<br>Save: $O(N)$ | $O(N)$ |
| **Image Posts** | **Enhancement 1:** Image attachments | Multi-part form uploads with secure hash naming and static image routing | Upload: $O(1)$ | $O(1)$ memory |
| **Threaded Comments** | **Enhancement 2:** Replies to comments (nested tree) | **N-ary Tree** (`CommentNode`) with **Recursive DFS Traversal** for indentation and counting | Add reply: $O(1)$<br>DFS render: $O(C)$ | $O(C)$ |
| **Post Likes** | **Enhancement 2:** Likes on posts | **Hash Set** (`set[str]`) for duplicate-free instant like toggling | Toggle like: $O(1)$ | $O(L)$ |
| **Notifications Inbox** | **Enhancement 3:** Alerts for requests, likes, comments | **FIFO Queue** (`collections.deque[Notification]`) with unread counters | Enqueue: $O(1)$<br>Fetch: $O(N)$ | $O(N)$ |
| **Trending Posts** | **Enhancement 4:** Trending posts among connections | **Max-Heap** (`heapq`) ranking posts by engagement score $E = \text{likes} + 1.5 \times \text{comments}$ | $O(P + T \log P)$ | $O(P)$ |
| **Communities & Groups** | **Enhancement 5:** Closely connected student clusters | **Disjoint Set Union (DSU / Union-Find)** with path compression & union by rank, plus **BFS Connected Components** | $O(E \cdot \alpha(V)) \approx O(E)$ | $O(V)$ |
| **Undo / Redo Action Stack** | **Enhancement 6:** Undo actions using a stack | **LIFO Dual-Stack** (`list`) tracking invertible command objects (`ActionStack`) | Push: $O(1)$<br>Pop/Undo: $O(1)$ | $O(U)$ |
| **Interactive Infographics & Graph Analytics** | **Innovation 1:** Creative graph metrics & network health | Live computation of **Graph Density**, **Degree Centrality Leaders**, **All-Pairs BFS Hop Distribution**, **DSU Community Partitioning**, and **Inverted Index Skills Spectrum** | $O(V \cdot (V + E))$ | $O(V + E)$ |
| **Post Reactions & Personal Bookmarks** | **Innovation 2:** Expressive reactions & private reading list | **Hash Set** (`set[int]`) bookmarks per student; multi-reaction dictionary (`idea`, `rocket`, `applause`, `like`) | Toggle: $O(1)$<br>Filter: $O(B)$ | $O(B)$ |
| **Hashtag Topic Filtering** | **Innovation 3:** Tag extraction & topic search | Regex hashtag extraction (`#Tag`) and inverted index tag filtering on feed | Filter: $O(P)$ | $O(T)$ |
| **Study Partner Matcher** | **Innovation 4:** Teammate / Study Buddy Matcher | **Inverted Index** (`dict[skill, set[username]]`) + **Jaccard Skill Overlap** | Query: $O(1)$<br>Matching: $O(\text{candidates})$ | $O(\text{Skills} \cdot V)$ |
| **Interactive 2D Graph Visualizer** | **Innovation 5:** Live Canvas Graph Explorer | Client-side physics layout in Chanakya Terracotta & Gold with interactive node dragging and animated BFS shortest-path glowing highlights | 60 FPS Canvas render | $O(V + E)$ |

---

## 🚀 Quick Start & How to Run

### 1. Requirements
- Python 3.10+ (Tested on Python 3.12, 3.13, 3.14).
- Dependencies: Only `Flask` is required (all DSA algorithms are built purely in Python standard library):
```powershell
pip install Flask
```

### 2. Seed Rich Demo Network
Pre-populates 10 realistic university students (Hemanth, Prajwal, Priya, Rahul, Asha, Dev, Meera, Kabir, Leela, Ravi), graph connections, nested discussions, study groups, and pending requests:
```powershell
python seed_demo.py
```

### 3. Launch the Modern Web Application
```powershell
python main.py
```
Open your browser at **[http://127.0.0.1:5000](http://127.0.0.1:5000)**.

### 4. Launch the Interactive Console Menu (For Viva Defense)
To demonstrate strict separation of concerns to the faculty:
```powershell
python main.py --cli
```

---

## 🔑 Demo Login Credentials

All sample accounts share the demo password: `CampusDemo2026`

| Username | Student Name | Department / Programme | Key Demonstration Features |
|---|---|---|---|
| `hemanth_cu_250` | Hemanth Raj B V | Electrical & Computer Science (Year 2) | Rover PCB project post, owner of Hardware Lab group, 5 connections |
| `stormbreaker` | Prajwal A Gowda | Electrical & Electronics (Year 2) | Mesh telemetry post, group member, pending request to Meera |
| `kitty` | Kavya Shree M | Computer Science (AI) (Year 2) | Vision AI post, owner of AI & Vision Guild |
| `asha` | Ananya K S | Computer Science (AI) (Year 2) | Owner of DSA Study Circle, pending request from Ravi |
| `meera` | Pankaj R Gowda | Computer Science (AI) (Year 3) | Prefix search post with nested discussion thread |

---

## 🧠 Viva Voce (Q&A) Revision Guide

### Q1: Why is a Trie superior to a linear substring search for search suggestions?
> **Answer:** A linear scan over $N$ users requires checking $N$ strings, yielding $O(N \cdot K)$ time complexity where $K$ is average name length. In contrast, a **Trie (Prefix Tree)** traverses from root down the prefix in $O(L)$ time where $L$ is prefix length, completely independent of the total number of students in the database. A DFS traversal on the subtree then collects top $M$ autocomplete suggestions in $O(M)$ time.

### Q2: Why does Breadth-First Search (BFS) guarantee the shortest connection chain?
> **Answer:** In an unweighted graph, all edges represent equal unit distance (1 connection hop). BFS explores vertices in strictly increasing order of distance from the source vertex using a **First-In, First-Out (FIFO) Queue**. When the destination vertex is first encountered, it is guaranteed to have been reached along the minimum number of hops. We reconstruct the shortest path using a `parent` dictionary in $O(V + E)$ time.

### Q3: How does the K-Way Merge feed algorithm using a Heap outperform simple sorting?
> **Answer:** If a user has $K$ connections who have published $N_{\text{total}}$ posts, naive concatenation followed by sorting takes $O(N_{\text{total}} \log N_{\text{total}})$ time. However, each individual connection's post list is already chronologically ordered. By maintaining a **Min/Max-Heap of size $K$** containing only the latest post index of each author, fetching the top $P$ posts takes only $O(P \log K)$ time and $O(K)$ extra space.

### Q4: How is the N-ary Comment Tree implemented?
> **Answer:** Each comment is modeled as a tree node (`Comment`) containing an ID, author, text, timestamp, an optional `parent_id`, and a list of child `replies: list[Comment]`. Top-level comments attach directly to the post, while replies attach as children to their parent comment node. When counting total engagement or rendering nested comment threads, a recursive **Depth-First Search (DFS)** traverses each subtree.

### Q5: How do Disjoint Set Union (DSU) and Connected Components identify student communities?
> **Answer:** An automated community is an equivalence class of mutually reachable students in the graph. Using DSU with **Path Compression** and **Union by Rank**, each accepted edge performs a `union(u, v)`. In $O(E \cdot \alpha(V))$ nearly linear time, all students partition into disjoint trees where each tree's root represents a distinct community cluster.

### Q6: How does the ActionStack enable Undo and Redo?
> **Answer:** The undo system uses the Command Pattern backed by two **Last-In, First-Out (LIFO) Stacks**: `undo_stack` and `redo_stack`. When an action occurs (e.g., deleting post #1), an `Action` object containing forward and inverse lambdas is pushed onto `undo_stack`. Calling `undo()` pops the top action, invokes its reverse function (restoring the post with all its likes and comment tree intact), and pushes it to `redo_stack`.

---

## 📁 Project Directory Structure
```
campus_connect/
├── core/                        # Pure In-Memory Data Structures & Algorithms
│   ├── security.py             # PBKDF2-HMAC-SHA256 password hashing & salt
│   ├── users.py                # Hash Table user store and profile management
│   ├── trie.py                 # Prefix Tree (Trie) with Stack DFS autocomplete
│   ├── graph.py                # Adjacency List graph, BFS shortest path, Jaccard
│   ├── requests_mgr.py         # Directed requests queue (collections.deque)
│   ├── posts.py                # K-Way heap feed, N-ary comment tree, trending heap
│   ├── notifications.py        # FIFO queue notification inbox
│   ├── groups.py               # Study groups, group wall chat, DSU communities
│   ├── undo.py                 # LIFO dual-stack Undo / Redo command manager
│   ├── skills_index.py         # Inverted Index for skill-based partner matching
│   ├── storage.py              # Atomic JSON snapshot persistence
│   └── engine.py               # Master Engine Facade uniting all DSA modules
├── ui/
│   └── console.py              # Interactive Terminal Menu CLI for viva defense
├── static/
│   ├── style.css               # Chanakya University Terracotta Crimson & Sandstone Gold theme
│   ├── search.js               # Trie search autocomplete & upload previews
│   └── images/                 # Genuine Chanakya University campus photography
│       ├── chanakya_admin_flag.jpg       # Main Administrative block with Indian flag
│       ├── chanakya_academic_block.jpg   # Honeycomb academic building and courtyard
│       └── chanakya_night_walkway.jpg    # Evening illuminated campus walkway
├── templates/
│   ├── base.html               # Shared layout, navigation bar, floating undo toast
│   ├── parts.html              # Reusable macros (person, post_card, comment_thread)
│   ├── feed.html               # Campus feed, composer, tabs, hashtag filter
│   ├── connections.html        # Adjacency list friends, incoming queue, suggestions
│   ├── profile.html            # Profile, degree of connection, BFS shortest chain
│   ├── edit_profile.html       # Profile update form
│   ├── groups.html             # Active study groups and DSU community clusters
│   ├── group_detail.html       # Group wall chat, threaded replies, members roster
│   ├── notifications.html      # Notifications FIFO queue inbox
│   ├── study_partners.html     # Inverted Index skill matching & partner finder
│   ├── graph.html              # Interactive 2D HTML5 Canvas Force-Directed Graph
│   ├── analytics.html          # Creative Infographics & Network Analytics Dashboard
│   ├── login.html              # Dedicated split-screen student portal login
│   └── signup.html             # Dedicated student profile registration portal
├── uploads/                    # User uploaded image attachments
├── app.py                      # Flask Web Application routing & REST endpoints
├── main.py                     # Root launcher (Web UI or Console CLI)
├── seed_demo.py                # Rich sample dataset generator with tags & reactions
├── test_app.py                 # Automated verification test suite (100% pass)
└── README.md                   # Full documentation & viva revision guide
```
