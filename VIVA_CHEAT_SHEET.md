# 🎓 Chanakya Connect — DSA Viva Defense & Presentation Cheat Sheet
**Course:** Data Structures & Algorithms (III Semester B.Tech, 2026)  
**Institution:** School of Engineering, Chanakya University, Bangalore  
**Faculty Evaluator:** Prof. Nitish Hegde  
**Candidate:** Hemanth Raj B V (`hemanth_cu_250`) & Team  

---

## ⚡ 1. The 30-Second Elevator Pitch

> *"Chanakya Connect is an academic and technical collaboration platform built from the ground up using **pure in-memory Data Structures and Algorithms in Python**.*  
> *Every single user interaction is powered by a specific, optimal data structure: friendship networks are modeled as **undirected graphs with BFS shortest-path queries**; the campus feed uses a **Min/Max-Heap $K$-Way Merge**; searches use a **Trie with stack DFS traversal**; threaded discussions are **N-ary Trees**; student communities are clustered using **Disjoint Set Union (DSU)**; undo/redo actions use **dual LIFO stacks**; and study-buddy matching is powered by an **Inverted Index**.*  
> *All computations run in RAM with zero database query bloat, persisting atomic JSON snapshots for restart durability."*

---

## 🧠 2. Complete Data Structure & Algorithm Architecture Mapping

| Feature | Primary Data Structure | Key Algorithm | Time Complexity | Space Complexity | Python Source Module |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **User Store & Lookup** | Hash Table (`dict[str, User]`) | Python Hash Map | **Lookup:** $O(1)$ avg<br>**Insert:** $O(1)$ | $O(V)$ | `core/auth.py` |
| **Password Security** | Cryptographic KDF | PBKDF2-HMAC-SHA256 (300k rounds) + 16B Salt | $O(\text{rounds})$ computation | $O(1)$ | `core/auth.py` |
| **Friendship Network** | Undirected Graph $G(V, E)$ | Adjacency List (`dict[str, set[str]]`) | **Add edge:** $O(1)$<br>**Neighbors:** $O(1)$ | $O(V + E)$ | `core/network.py` |
| **Shortest Connection Path** | FIFO Queue (`collections.deque`) | **Breadth-First Search (BFS)** | $O(V + E)$ | $O(V)$ | `core/network.py` |
| **Connection Requests** | FIFO Queue (`collections.deque`) | First-In, First-Out Queue | **Enqueue:** $O(1)$<br>**Dequeue:** $O(1)$ | $O(R)$ | `core/network.py` |
| **Mutual Friends** | Hash Set (`set[str]`) | Set Intersection $N(u) \cap N(v)$ | $O(\min(\text{deg}(u), \text{deg}(v)))$ | $O(\text{mutual})$ | `core/network.py` |
| **Friend Recommendations** | 2-Hop Candidate Set | **Jaccard Similarity Coefficient**<br>$J(u,v) = \frac{\|N(u) \cap N(v)\|}{\|N(u) \cup N(v)\|}$ | $O(\text{deg}(u) \cdot \overline{\text{deg}})$ | $O(\text{candidates})$ | `core/network.py` |
| **Personalized Home Feed** | Min/Max Heap (`heapq`) | **$K$-Way Merge Algorithm** | $O(P \log K)$ | $O(K)$ | `core/posts.py` |
| **Trending Posts** | Max-Heap (`heapq`) | Engagement Score Heap Sorting | $O(P \log P)$ | $O(P)$ | `core/posts.py` |
| **Prefix Autocomplete Search** | Multi-way Prefix Tree (**Trie**) | Trie Traversal + **Stack-based DFS** | **Search:** $O(L + M)$<br>*(Independent of $V$!)* | $O(L \cdot \Sigma)$ | `core/search.py` |
| **Nested Comment Threads** | **N-ary Tree** (`CommentNode`) | Recursive Preorder Tree Traversal (DFS) | **Insert:** $O(1)$<br>**Render:** $O(C)$ | $O(C)$ | `core/posts.py` |
| **Student Community Clusters** | **Disjoint Set Union (DSU)** | Union by Rank + Path Compression | $O(E \cdot \alpha(V)) \approx O(E)$ | $O(V)$ | `core/features.py` |
| **Undo / Redo Action History** | **Dual LIFO Stacks** (`list`) | Command Pattern (Undo & Redo Stacks) | **Push:** $O(1)$<br>**Pop:** $O(1)$ | $O(A)$ | `core/features.py` |
| **Study Partner Matcher** | **Inverted Index** | Skill Hash Map to Student Sets + Jaccard | **Lookup:** $O(1)$<br>**Match:** $O(\text{candidates})$ | $O(S \cdot U)$ | `core/features.py` |
| **Notifications Inbox** | FIFO Queue (`collections.deque`) | Chronological Event Queue | **Push:** $O(1)$<br>**Pop:** $O(1)$ | $O(N)$ | `core/features.py` |
| **Network Visualizer** | 2D Force-Directed Graph | Spring-Embedder Simulation on Canvas | $O(V + E)$ per frame | $O(V + E)$ | `templates/graph.html` |

---

## 🎯 3. The 8 High-Yield Viva Questions & Perfect Answers

### Q1: Why did you choose an Adjacency List over an Adjacency Matrix for the social network?
**Answer:**  
*"A campus network is a **sparse graph** where $|E| \ll |V|^2$. If our campus has 1,000 students and each has an average of 15 friends, an Adjacency Matrix would allocate $1,000 \times 1,000 = 1,000,000$ cells ($O(V^2)$ memory), 98.5% of which would be empty zeros.  
An **Adjacency List (`dict[str, set[str]]`)** only uses $O(V + E)$ memory ($1,000 + 15,000$ entries). Furthermore, finding a student's friends in an adjacency list takes $O(1)$ time to access the set, whereas an adjacency matrix requires scanning an entire row in $O(V)$ time."*

---

### Q2: Why is Breadth-First Search (BFS) guaranteed to find the shortest path, and why can't DFS do this?
**Answer:**  
*"BFS explores the graph **level by level** (radially outward) using a First-In, First-Out (**FIFO Queue**). Because all friendship edges in our network have uniform weight (each represents exactly 1 hop), BFS explores all 1-hop neighbors before any 2-hop neighbors, and all 2-hop neighbors before 3-hop neighbors.  
Therefore, the first time the destination node is dequeued, the path traced back through parent pointers is mathematically guaranteed to have the minimum number of edges.  
DFS, on the other hand, follows a path deeply along a branch until it hits a dead end, which can yield a valid path, but rarely the shortest one, and can easily get trapped in long cycles."*

---

### Q3: How does your K-Way Feed Merge work and why is it superior to sorting all posts?
**Answer:**  
*"Each student's friends maintain their own chronological list of posts. If Alice is connected to $K$ friends, we have $K$ pre-sorted streams.  
A naive approach would gather all posts from all friends ($P$ total posts) and sort them using Timsort, which takes $O(P \log P)$ time.  
Instead, we implement a **$K$-Way Merge using a Min/Max-Heap (`heapq`)**:  
1. We initialize a heap of size $K$ with the latest post from each of the $K$ friends ($O(K \log K)$).  
2. We repeatedly extract the most recent post ($O(\log K)$) and push the next post from that specific friend into the heap.  
3. Total time is **$O(P \log K)$**. When $K = 20$ friends and $P = 5,000$ posts, $\log_2(20) \approx 4.3$ compared to $\log_2(5000) \approx 12.3$ — making the Heap merge almost **3x faster**."*

---

### Q4: How does the Trie prefix search beat conventional database text searching?
**Answer:**  
*"In a traditional database or list scan, searching for a name starting with `"al"` requires iterating through all $N$ records, taking $O(N \cdot L)$ time.  
In our **Prefix Tree (Trie)**:  
1. The root has 26+ character branches.  
2. Navigating to `"a"` $\rightarrow$ `"l"` takes exactly $L = 2$ operations, **completely independent of how many thousands of students are registered ($O(L)$)**.  
3. From that prefix node, we run a **Stack-based DFS traversal** that terminates as soon as $M$ matching students are gathered ($O(M)$).  
Total query time is $O(L + M)$, providing sub-millisecond autocomplete as the user types."*

---

### Q5: What is Disjoint Set Union (DSU) and what are its two critical optimizations?
**Answer:**  
*"DSU (Union-Find) partitions students into connected community clusters. It maintains a `parent` pointer array/dict and a `rank` dict.  
The two optimizations are:  
1. **Path Compression** in `find(x)`: When looking up the representative root of $x$, every node on the path is directly updated to point directly to the root: `parent[i] = find(parent[i])`. This flattens the tree height to near 1.  
2. **Union by Rank** in `union(x, y)`: We always attach the tree with smaller rank (height) underneath the root of the tree with larger rank, preventing degenerate linked-list trees.  
Combined, these two optimizations achieve an amortized time complexity of **$O(\alpha(V))$** per operation, where $\alpha$ is the Inverse Ackermann function ($\alpha(V) < 5$ for all realistic universe values). Total clustering of the whole network runs in **$O(E \cdot \alpha(V)) \approx O(E)$** time."*

---

### Q6: How are nested comments structured and rendered?
**Answer:**  
*"Each comment is an instance of `CommentNode` with an `id`, `author`, `text`, and a `children: list[CommentNode]`, forming an **N-ary Tree**.  
- When a student replies to comment #4, we locate comment #4 and append the reply to its `children` list in $O(1)$ time.  
- To render the discussion thread in the HTML template, we perform a **Recursive Preorder Tree Traversal (DFS)**. As we traverse, we pass a `depth` integer which maps directly to CSS indentation (`margin-left: depth * 24px`), allowing unlimited levels of nested replies without any SQL recursive CTE overhead."*

---

### Q7: How is the Undo/Redo mechanism architected?
**Answer:**  
*"It implements the **Command Pattern** using **two LIFO Stacks** (`undo_stack` and `redo_stack`).  
When a user deletes a post:  
1. The post object, its like set, and its entire comment tree are captured in an invertible closure.  
2. An `Action(description, undo_fn, redo_fn)` object is pushed onto `undo_stack` in $O(1)$ time.  
3. When the user clicks **Undo**, we pop the action from `undo_stack`, execute `undo_fn()`, which re-inserts the post and restores its likes and comments, and push it onto `redo_stack`.  
4. If a new action is performed, the `redo_stack` is cleared to maintain causal consistency."*

---

### Q8: What is Jaccard Similarity and how is it used in "People You May Know"?
**Answer:**  
*"Jaccard Similarity measures the overlap ratio between two finite sets:  
$$J(A, B) = \frac{|A \cap B|}{|A \cup B|}$$  
For student $u$, we examine all 2-hop candidates $v$ (friends-of-friends who are not yet connected to $u$).  
- $A = N(u)$ (neighbors of $u$)  
- $B = N(v)$ (neighbors of $v$)  
The intersection $|A \cap B|$ is the count of mutual friends. The union $|A \cup B|$ is the total unique friends between both.  
Candidates are ranked descending by $J(u, v)$, recommending students who share the strongest relative social cohesion."*

---

## 🎬 4. The 3-Minute Live Demonstration Flow

Follow this exact script when presenting to the evaluator:

### Step 1: Open the Application
- Open terminal: `python main.py`
- Open browser at `http://127.0.0.1:5000`
- Log in as **`hemanth_cu_250`** (Password: `CampusDemo2026`).

### Step 2: Showcase Campus Feed & Post Interactions (Heap + N-ary Tree)
- Point out the **Campus Feed**: Explain that the feed is constructed via **$K$-Way Merge Heap** from Alice, Bob, and connected friends.
- Click **Reactions**: Click the **Idea (💡)** or **Rocket (🚀)** reaction on a post.
- Open a post to show **Nested Comments**: Add a reply to an existing comment to demonstrate the **N-ary Tree recursive DFS rendering**.

### Step 3: Demonstrate Live Trie Prefix Autocomplete Search
- Click on the search bar in the top navigation bar.
- Type `"st"` $\rightarrow$ instantly displays **Prajwal A Gowda (`@stormbreaker`)**.
- Type `"ee"` $\rightarrow$ instantly displays **Meera Nair (`@meera`)**.
- **Viva talking point:** *"This is a Prefix Trie running DFS on a LIFO stack in $O(L + M)$ time in RAM."*

### Step 4: Shortest Connection Chain & Network Graph (BFS)
- Navigate to `@stormbreaker`'s profile (`/students/stormbreaker`).
- Highlight the **Network Distance Badge**: Shows **"Degree 1: Direct Connection"**.
- Navigate to `@kabir`'s profile (`/students/kabir`).
- Highlight the **BFS Chain Banner**: Shows **"Degree 2: you ➔ stormbreaker ➔ kabir"**.
- **Viva talking point:** *"This path is computed in real-time using BFS queue traversal in $O(V + E)$ time."*

### Step 5: Network Visualizer & DSU Communities (`/network/graph`)
- Click **"Network"** $\rightarrow$ **"Interactive 2D Visualizer"**.
- Show the interactive HTML5 Canvas graph:
  - Vertices are sized proportional to their **degree centrality** $|N(u)|$.
  - Colors represent **DSU Community Clusters** computed via Disjoint Set Union with Path Compression.
  - Hover or click nodes to see neighbor highlights.

### Step 6: Study Partners & Inverted Index (`/study-partners`)
- Click **"Study Partners"** in the navigation bar.
- Show automated matches based on Hemanth's skills (`Python`, `3D Modelling`, `Verilog`, `PCB Design`).
- **Viva talking point:** *"This uses an Inverted Index mapping skills to sets of student IDs, matching complementary skills in $O(1)$ lookup time."*

### Step 7: Undo / Redo in Action
- Create a test post: *"Testing Undo Stack deletion"*.
- Click **Delete Post** $\rightarrow$ post disappears.
- Click the **Undo (↺)** button in the top navigation bar $\rightarrow$ post and its state are instantly restored!
- **Viva talking point:** *"This is a Command Pattern backed by dual LIFO stacks in $O(1)$ time."*

### Step 8: Algorithmic Analytics Dashboard (`/analytics`)
- Click the profile dropdown $\rightarrow$ **"Analytics Dashboard"**.
- Point out the creative infographics:
  - **Graph Density** ($\frac{2|E|}{|V|(|V|-1)}$)
  - **Degree Distribution** bar chart
  - **BFS Shortest Path Distance Distribution** (1-hop vs 2-hop vs 3-hop)
  - **Technical Skill Frequency Spectrum** from the Inverted Index.

---

## 💻 5. Quick Terminal CLI Commands

For professors who want to verify in the terminal console without a browser:

```powershell
# 1. Run the Interactive Console CLI
python main.py --cli

# 2. Run the Automated 18-Test DSA Engine Suite
python test_app.py

# 3. Re-seed demo database from scratch
python seed_demo.py
```
