import os
import re
import sqlite3

# HERE = the folder this file is in
HERE = os.path.dirname(os.path.abspath(__file__))


def find_sql_folder():
    # looks for the SQL_FIles folder 
    for name in os.listdir(HERE):
        if name.lower() == "sql_files" and os.path.isdir(os.path.join(HERE, name)):
            return os.path.join(HERE, name)
    raise SystemExit("Can't find the SQL_FIles folder next to main.py")


def connect():
    # makes a brand new database file (game.db) every time the game starts
    # then runs both .sql files to create the tables and fill them with data
    path = os.path.join(HERE, "game.db")
    if os.path.exists(path):
        os.remove(path)
    db = sqlite3.connect(path)
    folder = find_sql_folder()
<<<<<<< Updated upstream
    for name in ("Game_Database.sql", "Case-1_Data.sql"):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            db.executescript(f.read())
=======
    scripts = []
    for name in ("Game_Database.sql", "Case-1_Data.sql"):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            scripts.append(f.read())
    # the file with the CREATE TABLE lines has to run first (the tables must exist
    # before data can go in), so we check the contents instead of trusting the file names
    scripts.sort(key=lambda text: "CREATE TABLE" not in text.upper())
    for text in scripts:
        db.executescript(text)
>>>>>>> Stashed changes
    return db


db = connect()


def q(sql, args=()):
    # shortcut: run a SQL query and give back all the rows
    return db.execute(sql, args).fetchall()


def save(sql, args=()):
    # shortcut: run a SQL command that CHANGES the database (INSERT / UPDATE)
    # commit() makes sure the change is really written to game.db
    db.execute(sql, args)
    db.commit()


#  LOAD DATA FROM SQL 

PLAYER_ID = q("SELECT Player_ID FROM Player LIMIT 1")[0][0]
CASE_ID = q("SELECT Case_ID FROM Cases LIMIT 1")[0][0]

# list of (room code, room name)
ROOMS = q("SELECT Location_Code, Location_Name FROM Locations ORDER BY Location_Code")
ROOM_NAMES = dict(ROOMS)  # lets us look up a room name by its code

# clue id (clue name, clue description)
CLUE_INFO = {cid: (name, " ".join(desc.split()))
             for cid, name, desc in q("SELECT Clue_ID, Clue_Name, Clue_Description FROM Clues")}

# every deduction as (sentence with a blank, full sentence, correct clue id, deduction id)
DEDUCTIONS = []
for did, full in q("SELECT Deduction_ID, Full_Sentence FROM Deductions ORDER BY Deduction_ID"):
    # the clue the player must pick is stored in the Deduction_Clues table
    answer = q("SELECT Clue_ID FROM Deduction_Clues WHERE Deduction_ID = ?", (did,))[0][0]
    # turns "(Rob) ran" into "___ ran" for the question, and "Rob ran" for the answer
    DEDUCTIONS.append((re.sub(r"\([^)]*\)", "___", full), re.sub(r"[()]", "", full), answer, did))

# which clue is locked inside which container: {clue id: container id}
LOCKED_CLUES = dict(q("SELECT Contained_Clues, Entity_ID FROM Containers"))


#   GAME STATE
room = ROOMS[0][0]  # the room you are in right now
journal = [] # clue ids you have found, in the order you found them
broken = set() # containers you have broken
solved = 0 # how many deductions you have finished


def visit(code):
    # saves the room to the Travels table (only the first time you go there)
    if not q("SELECT 1 FROM Travels WHERE Player_ID = ? AND Location_Code = ?", (PLAYER_ID, code)):
<<<<<<< Updated upstream
        save("INSERT INTO Travels (Player_ID, Location_Code) VALUES (?, ?)", (PLAYER_ID, code))
=======
        save("INSERT OR IGNORE INTO Travels (Player_ID, Location_Code) VALUES (?, ?)", (PLAYER_ID, code))
>>>>>>> Stashed changes


def look_around():
    # 1) get every clue that is in this room
    rows = q("SELECT Clue_ID, Clue_Name, Clue_Type FROM Clues WHERE Location_Code = ? ORDER BY Clue_ID", (room,))
    # a clue locked in a container stays hidden until you break that container
    clues = [(cid, name, ctype) for cid, name, ctype in rows
             if cid not in LOCKED_CLUES or LOCKED_CLUES[cid] in broken]

    # 2) get every container in this room, then keep only the ones still unbroken
    rows = q("""SELECT Containers.Entity_ID, Containers.Container_Name
                FROM Containers, Interactables
                WHERE Containers.Entity_ID = Interactables.Entity_ID
                AND Interactables.Location_Code = ?
                ORDER BY Containers.Entity_ID""", (room,))
    boxes = [(eid, name) for eid, name in rows if eid not in broken]

    # 3) show the options as a numbered list
    print(f"\nYou look around the {ROOM_NAMES[room]}. What do you do?")
    n = 0  
    for cid, name, ctype in clues:
        n += 1
<<<<<<< Updated upstream
        # people (Testimony clues) are confronted, everything else is inspected 
=======
        # people (Testimony clues) are confronted, everything else is inspected
>>>>>>> Stashed changes
        verb = "Confront" if ctype == "Testimony" else "Inspect"
        print(f"  {n}. {verb} {name}" + ("  (already in journal)" if cid in journal else ""))
    for eid, name in boxes:
        n += 1
        print(f"  {n}. Break {name}")
    print("  0. Back")
    if n == 0:
        print("  (nothing here)")

    # 4) ask the player to pick one
    pick = input("Choose > ").strip()
    if not (pick.isdigit() and 1 <= int(pick) <= n):
        return  # typed 0 or something invalid, so go back to the main menu
    pick = int(pick)

    if pick <= len(clues):
        # they picked a clue: show it and save it to the journal
        cid, name, ctype = clues[pick - 1]
        print(f"\n[{name}]\n{CLUE_INFO[cid][1]}")
        if cid not in journal:
            journal.append(cid)
<<<<<<< Updated upstream
            save("INSERT INTO Collects (Clue_ID, Player_ID) VALUES (?, ?)", (cid, PLAYER_ID))
=======
            save("INSERT OR IGNORE INTO Collects (Clue_ID, Player_ID) VALUES (?, ?)", (cid, PLAYER_ID))
>>>>>>> Stashed changes
            print("(Added to your journal.)")
    else:
        # they picked a container: mark it as broken so its clue shows up
        eid, name = boxes[pick - len(clues) - 1]
        broken.add(eid)
        save("UPDATE Containers SET Is_Broken = 1 WHERE Entity_ID = ?", (eid,))
        print(f"\nYou break {name}. Something is inside! Look around again.")


def travel():
    # lets the player pick another room to move to
    global room
    print("\nWhere do you want to go?")
    for i, (code, name) in enumerate(ROOMS, 1):
        print(f"  {i}. {name}" + ("  (you are here)" if code == room else ""))
    print("  0. Back")
    pick = input("Go to > ").strip()
    if pick.isdigit() and 1 <= int(pick) <= len(ROOMS):
        room = ROOMS[int(pick) - 1][0]
        visit(room)
        print(f"\nYou walk to the {ROOM_NAMES[room]}.")


def show_journal():
    # prints every clue the player has found so far
    if not journal:
        print("\nYour journal is empty. Look around and inspect things.")
        return
    print("\n--- JOURNAL ---")
    for cid in journal:
        print(f"* {CLUE_INFO[cid][0]}: {CLUE_INFO[cid][1]}")


def deduce():
    # shows the next deduction sentence and lets the player fill in the blank
    global solved
    if not journal:
        print("\nYou have no clues yet.")
        return
    blank, full, answer, did = DEDUCTIONS[solved]  # deductions are done in order
    print(f"\nDeduction {solved + 1} of {len(DEDUCTIONS)}:\n\n   {blank}\n")
    print("Which clue fills the blank?")
    for i, cid in enumerate(journal, 1):
        print(f"  {i}. {CLUE_INFO[cid][0]}")
    print("  0. Back")
    pick = input("Your answer > ").strip()
    if pick.isdigit() and 1 <= int(pick) <= len(journal):
        if journal[int(pick) - 1] == answer:
            solved += 1  # correct, so the next deduction unlocks
<<<<<<< Updated upstream
            save("INSERT INTO Completes (Player_ID, Deduction_ID) VALUES (?, ?)", (PLAYER_ID, did))
=======
            save("INSERT OR IGNORE INTO Completes (Player_ID, Deduction_ID) VALUES (?, ?)", (PLAYER_ID, did))
>>>>>>> Stashed changes
            print(f"\nCorrect! {full}")
        else:
            print("\nThat doesn't fit. Check your journal and try again.")


# MAIN LOOP HERe

# the starting room counts as visited
visit(room)

# prints the case story from the Cases table ("Title, details...")
title, _, details = q("SELECT Case_Details FROM Cases LIMIT 1")[0][0].partition(", ")
print("=== KICK BUTTS, TAKE NAMES ===")
print(f"Case 1: {title}")
print(" ".join(details.split()))

# keeps showing the menu until every deduction is solved (or the player quits)
while solved < len(DEDUCTIONS):
    print(f"\n--- {ROOM_NAMES[room]} | Clues: {len(journal)} | Deductions: {solved}/{len(DEDUCTIONS)} ---")
    print("1. Look around     - confront people, inspect things or break containers")
    print("2. Go to a room    - travel somewhere else")
    print("3. Journal         - read every clue you have found")
    print("4. Make deduction  - fill in the next blank")
    print("0. Quit")
    choice = input("What do you do? > ").strip()

    # the "switch": runs a different function depending on what was typed
    match choice:
        case "1":
            look_around()
        case "2":
            travel()
        case "3":
            show_journal()
        case "4":
            deduce()
        case "0":
            print("Thanks for playing!")
            break
        case _:
            print("Please type 0, 1, 2, 3 or 4.")
else:
    # the while loop ended because every deduction is solved
    # save that the player solved the case and mark the case as completed
<<<<<<< Updated upstream
    save("INSERT INTO Solves (Player_ID, Case_ID) VALUES (?, ?)", (PLAYER_ID, CASE_ID))
=======
    save("INSERT OR IGNORE INTO Solves (Player_ID, Case_ID) VALUES (?, ?)", (PLAYER_ID, CASE_ID))
>>>>>>> Stashed changes
    save("UPDATE Cases SET Is_Completed = 1 WHERE Case_ID = ?", (CASE_ID,))
    print("\n*** CASE SOLVED! Rob Burns is the thief. ***")