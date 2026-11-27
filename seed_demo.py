"""Seed rich demonstration data for Chanakya Connect.

Populates realistic student profiles, graph connections, post discussions,
nested comment trees, study groups, and notifications for viva and grading.
"""

import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.engine import Engine

DEFAULT_PASSWORD = "CampusDemo2026"


def seed_demo(db_path: str = "data.json", overwrite: bool = True) -> Engine:
    target_path = Path(db_path)
    if target_path.exists() and not overwrite:
        print(f"Data file '{db_path}' already exists. Skipping overwrite.")
        return Engine(str(target_path))

    if target_path.exists() and overwrite:
        target_path.unlink(missing_ok=True)

    engine = Engine(str(target_path))

    print("--- 1. Registering Students ---")
    students = [
        (
            "hemanth_cu_250",
            "HEMANTH RAJ B V",
            "Electrical & Computer Science",
            "2",
            "Passionate about embedded systems, 3D modelling, PCB design, and full-stack algorithms.",
            ["Python", "Java", "C++", "SQL", "HTML", "Figma", "Verilog", "3D Modelling", "PCB Design"],
        ),
        (
            "stormbreaker",
            "Prajwal A Gowda",
            "Electrical & Electronics",
            "2",
            "Building robotics prototypes, IoT nodes, and low-latency microcontrollers.",
            ["Python", "Arduino", "C", "IoT", "Robotics"],
        ),
        (
            "kitty",
            "Kavya Shree M",
            "Computer Science (AI)",
            "2",
            "Exploring neural networks, computer vision, and graph theory.",
            ["Python", "C++", "PyTorch", "OpenCV", "Algorithms"],
        ),
        (
            "legend",
            "Likhith Gowda",
            "Electronics & VLSI",
            "2",
            "Circuits enthusiast, signal processing, and FPGA development.",
            ["Circuits", "Sensors", "Verilog", "Python", "MATLAB"],
        ),
        (
            "asha",
            "Ananya K S",
            "Computer Science (AI)",
            "2",
            "Focusing on graph algorithms and finding the most efficient routes on campus.",
            ["Python", "Graphs", "Algorithms", "Data Science"],
        ),
        (
            "dev",
            "Darshan Gowda",
            "Electronics & Computer Science",
            "2",
            "I like making small embedded gadgets beep, blink, and communicate wirelessly.",
            ["Arduino", "C", "Circuits", "Robotics"],
        ),
        (
            "meera",
            "Pankaj R Gowda",
            "Computer Science (AI)",
            "3",
            "Developing indexing tools and prefix tries for academic notes retrieval.",
            ["Python", "Search", "NLP", "Flask", "Data Structures"],
        ),
        (
            "kabir",
            "SJ Ruchith Gowda",
            "Electronics & VLSI",
            "2",
            "Calibrating smart soil sensors and weather station telemetry nodes.",
            ["Sensors", "C", "Hardware", "Circuits"],
        ),
        (
            "leela",
            "Lavanya R",
            "Computer Science (AI)",
            "1",
            "First year student learning modern web engineering and design systems.",
            ["HTML", "CSS", "JavaScript", "UI/UX", "Figma"],
        ),
        (
            "ravi",
            "Rakshith Gowda",
            "Electronics & Computer Science",
            "2",
            "Designing precision digital timers and lab instruments.",
            ["Circuits", "Electronics", "PCB Design", "C"],
        ),
    ]

    for uname, name, prog, year, bio, skills in students:
        engine.signup(
            username=uname,
            password=DEFAULT_PASSWORD,
            name=name,
            programme=prog,
            year=year,
            bio=bio,
            skills=skills,
        )

    print("--- 2. Building Graph Network (Undirected Edges & Requests) ---")
    # Connections for Hemanth
    connections = [
        ("hemanth_cu_250", "stormbreaker"),
        ("hemanth_cu_250", "kitty"),
        ("hemanth_cu_250", "legend"),
        ("hemanth_cu_250", "asha"),
        ("hemanth_cu_250", "dev"),
        # Other friendships
        ("asha", "dev"),
        ("asha", "meera"),
        ("dev", "kabir"),
        ("meera", "kabir"),
        ("kabir", "leela"),
        ("kitty", "legend"),
        ("kitty", "meera"),
    ]

    for u, v in connections:
        engine.login(u, DEFAULT_PASSWORD)
        engine.send_request(v)
        engine.login(v, DEFAULT_PASSWORD)
        engine.accept_request(u)

    # Pending requests
    # Ravi sends request to Hemanth and Asha
    engine.login("ravi", DEFAULT_PASSWORD)
    engine.send_request("hemanth_cu_250")
    engine.send_request("asha")

    # Prajwal sends request to Meera
    engine.login("stormbreaker", DEFAULT_PASSWORD)
    engine.send_request("meera")

    print("--- 3. Publishing Project Updates & Technical Ideas ---")
    # Hemanth's post
    engine.login("hemanth_cu_250", DEFAULT_PASSWORD)
    p1 = engine.create_post(
        "Finished routing the 4-layer PCB for our autonomous campus rover! Tested motor drivers, buck converters, and CAN bus transceiver traces. 3D printed the custom chassis bracket yesterday. #Robotics #Hardware #Circuits",
    )

    # Prajwal's post
    engine.login("stormbreaker", DEFAULT_PASSWORD)
    p2 = engine.create_post(
        "Benchmarked ESP32 mesh nodes with MQTT telemetry. Latency dropped to under 18ms across 6 hop relays in the engineering wing corridor. #IoT #Embedded",
    )

    # Meera's post
    engine.login("meera", DEFAULT_PASSWORD)
    p3 = engine.create_post(
        "Implemented a Trie (Prefix Tree) for indexing Chanakya course notes! Sub-millisecond lookup across 5,000 lecture slides. Looking for sample handwritten notes to test OCR integration. #DSA #Algorithms",
    )

    # Dev's post
    engine.login("dev", DEFAULT_PASSWORD)
    p4 = engine.create_post(
        "Lab timer prototype v2 is assembled. Fixed the inductive kickback bug on the buzzer with a flyback diode. Next step is state persistence in EEPROM. #Circuits #Hardware",
    )

    # Priya's post
    engine.login("kitty", DEFAULT_PASSWORD)
    p5 = engine.create_post(
        "Trained a lightweight MobileNetV3 on the edge camera dataset. Reached 94.2% precision on campus student badge detection with 45 FPS on Raspberry Pi 4. #AI #ComputerVision",
    )

    # Kabir's post
    engine.login("kabir", DEFAULT_PASSWORD)
    p6 = engine.create_post(
        "Calibrated capacitive soil moisture sensors against gravimetric soil samples in the botany courtyard. Nonlinear curve fitting gave an R^2 of 0.984. #Sensors #Data",
    )

    print("--- 4. Adding Likes, Reactions, Bookmarks and Nested Comment Trees ---")
    # Reactions on posts
    engine.login("stormbreaker", DEFAULT_PASSWORD)
    engine.react_to_post(p1.id, "rocket")
    engine.login("kitty", DEFAULT_PASSWORD)
    engine.react_to_post(p1.id, "idea")
    engine.login("legend", DEFAULT_PASSWORD)
    engine.like_post(p1.id)
    engine.login("dev", DEFAULT_PASSWORD)
    engine.react_to_post(p1.id, "applause")
    engine.login("asha", DEFAULT_PASSWORD)
    engine.like_post(p1.id)

    # Bookmarks for Hemanth
    engine.login("hemanth_cu_250", DEFAULT_PASSWORD)
    engine.toggle_bookmark(p3.id)
    engine.toggle_bookmark(p5.id)

    # Comments and nested replies on Hemanth's post
    engine.login("dev", DEFAULT_PASSWORD)
    c1 = engine.add_comment(p1.id, "That 4-layer stackup looks super clean! What trace width did you use for the 5V power bus?")

    # Nested reply to c1 from Hemanth
    engine.login("hemanth_cu_250", DEFAULT_PASSWORD)
    c2 = engine.add_comment(p1.id, "Used 40 mil traces on the top power plane layer with 2 oz copper weight to handle the inrush current of both stepper drivers.", parent_id=c1.id)

    # Reply to c2 from Prajwal
    engine.login("stormbreaker", DEFAULT_PASSWORD)
    engine.add_comment(p1.id, "Smart move on the 2 oz copper. Let me know when you run the dyno test on the chassis!", parent_id=c2.id)

    # Comment on Meera's post
    engine.login("asha", DEFAULT_PASSWORD)
    engine.like_post(p3.id)
    c3 = engine.add_comment(p3.id, "I can share my CSAI algorithms and graph notes for your test corpus!")
    engine.login("meera", DEFAULT_PASSWORD)
    engine.add_comment(p3.id, "Awesome! Sending you a file transfer link on the DSA group wall.", parent_id=c3.id)

    print("--- 5. Creating Study Groups & Communities ---")
    # Group 1: Hardware & Robotics Lab
    engine.login("hemanth_cu_250", DEFAULT_PASSWORD)
    g1 = engine.create_group("Hardware & Robotics Lab", "Collaborative space for circuit design, PCB layouts, robotics firmware, and 3D printing.")
    for member in ["stormbreaker", "dev", "legend", "kabir"]:
        engine.groups.add(g1.id, member)
    m1 = engine.post_to_group(g1.id, "Welcome everyone! Uploaded the Eagle and KiCad footprint libraries to the lab drive.")
    engine.login("stormbreaker", DEFAULT_PASSWORD)
    engine.post_to_group(g1.id, "Grabbed the footprints. I'll test the power supply board tonight.", reply_to=m1.id)

    # Group 2: DSA Study Circle
    engine.login("asha", DEFAULT_PASSWORD)
    g2 = engine.create_group("DSA Study Circle", "Daily algorithm problem solving, graph theory, trees, and viva revision.")
    for member in ["hemanth_cu_250", "meera", "kitty", "dev"]:
        engine.groups.add(g2.id, member)
    engine.post_to_group(g2.id, "Reviewing Breadth-First Search (BFS) and Dijkstra shortest path algorithms today at 4 PM in Seminar Hall 2.")

    # Group 3: AI & Vision Guild
    engine.login("kitty", DEFAULT_PASSWORD)
    g3 = engine.create_group("AI & Vision Guild", "Deep learning models, CNNs, Transformers, and embedded edge inferencing.")
    for member in ["hemanth_cu_250", "meera", "leela"]:
        engine.groups.add(g3.id, member)

    engine.logout()
    engine._save()

    print("\n========================================================")
    print("DEMO NETWORK SEEDED SUCCESSFULLY!")
    print(f"Data saved to: {target_path.resolve()}")
    print("Demo Login Credentials:")
    print("  Username: hemanth_cu_250   (Password: CampusDemo2026)")
    print("  Username: asha              (Password: CampusDemo2026)")
    print("  Username: stormbreaker      (Password: CampusDemo2026)")
    print("  Username: meera             (Password: CampusDemo2026)")
    print("========================================================\n")
    return engine


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else "data.json"
    seed_demo(db, overwrite=True)
