"""Main entrypoint for Chanakya Connect.

Usage:
    python main.py        -> Starts the modern Flask Web UI at http://127.0.0.1:5000
    python main.py --cli  -> Runs the interactive terminal Console UI for viva testing
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def print_startup_banner():
    print("""
====================================================================
   🎓 CHANAKYA CONNECT - CAMPUS NETWORKING PLATFORM (DSA)
   Chanakya University, Bangalore · III Semester B.Tech
====================================================================
  Core Data Structures & Algorithms in Memory:
   • Graph G(V, E) Adjacency List with Breadth-First Search (BFS)
   • PBKDF2-HMAC-SHA256 Salted Password Hashing
   • Trie (Prefix Tree) with Stack DFS Autocomplete Search
   • K-Way Feed Merge via Min/Max Heap Priority Queue (O(P log K))
   • N-ary Comment Tree with Recursive DFS Traversal
   • FIFO Queue (collections.deque) for Requests & Notifications
   • Disjoint Set Union (DSU / Union-Find) & BFS Communities
   • LIFO Dual-Stack Action History (Undo / Redo)
   • Inverted Index for Skill-Based Study Partner Matching
   • Interactive 2D HTML5 Canvas Graph Visualizer
====================================================================
  Modes:
   • Web UI:      http://127.0.0.1:5000
   • Console CLI: Run with 'python main.py --cli'
   • Demo Users:  hemanth_cu_250 / asha / stormbreaker / meera
   • Demo Pass:   CampusDemo2026
====================================================================
""")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("--cli", "-c", "console"):
        from ui.console import run
        run()
    else:
        print_startup_banner()
        from app import app
        app.run(host="127.0.0.1", port=5000, debug=True)
