import os # paths on the computer
import re # replacing the blank in deduction sentences
import sqlite3

# HERE = the folder this file is in
HERE = os.path.dirname(os.path.abspath(__file__))

# the Player table has no name column, so the name lives here
PLAYER_NAME = "Khick Heezbut"

# hard coded because only 1 case lmao
GATE_DEDUCTIONS = 5


# and the clue ids you get from inspecting the lockers
GATED_CONTAINERS = {3007, 3008}
GATED_CLUES = {6011, 6013}

# clues that are really just the container itself (Trash Can, Locker 1, Locker 2)
# they can only be inspected AFTER that container is broken (clue id -> container id)
CONTAINER_CLUES = {6011: 3007, 6013: 3008, 6014: 3009}

HYDE_BLOCKED = ('Hyde Presser: "Step away from those lockers. '
                'I don\'t know you well enough to let you dig through staff property."')


HYDE_TRUST = [
    'Hyde Presser: "You\'ve done your homework. Everything you said seems to make sense."',
    'Hyde Presser: "Alright, I trust you. Go ahead and look through the lockers."',
]


class GameError(Exception):
    pass


class GuardBlocked(GameError):
    # raised when Hyde stops the player (the message is Hyde's line, so main.py can show it as dialogue)
    pass


def find_sql_folder():
    # looks for the SQL_FIles folder (any capitalisation) next to this file
    for name in os.listdir(HERE):
        if name.lower() == "sql_files" and os.path.isdir(os.path.join(HERE, name)):
            return os.path.join(HERE, name)
    raise SystemExit("Can't find the SQL_FIles folder next to game.py")


def connect(path):
    # makes a brand new database file (game.db) every time the game starts
    # then runs both .sql files to create the tables and fill them with data
    # (":memory:" is used by the tests so no game.db file gets touched)
    if path != ":memory:" and os.path.exists(path):
        os.remove(path)
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys = ON")
    folder = find_sql_folder()
    scripts = []
    for name in ("Game_Database.sql", "Case-1_Data.sql"):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            scripts.append(f.read())
    # the file with the CREATE TABLE lines has to run first (the tables must exist
    # before data can go in), so we check the contents instead of trusting the file names
    scripts.sort(key=lambda text: "CREATE TABLE" not in text.upper())
    for text in scripts:
        db.executescript(text)
    return db


class Game:
    # how much AP each kind of action costs
    AP_COST = {"travel": 1, "search": 1, "interact": 1}

    def __init__(self, db_path=None):
        self.db = connect(db_path or os.path.join(HERE, "game.db"))
        self._load_data()

        # ok so these are basically the player's current stats while the game is running
        self.hp = self.player["hp_max"]
        self.ap = self.player["ap_max"]
        self.active_case = False
        self.location = None
        self.collected = []            # clue ids you have found, in the order you found them
        self.completed = set()         # deduction ids you have finished
        self.used_interactables = set()  # containers you have broken
        self.solved = False

    #   small SQL helpers  

    def _q(self, sql, args=()):
        # shortcut: run a SQL query and give back all the rows
        return self.db.execute(sql, args).fetchall()

    def _save(self, sql, args=()):
        # shortcut: run a SQL command that CHANGES the database (INSERT / UPDATE)
        # commit() makes sure the change is really written to game.db
        self.db.execute(sql, args)
        self.db.commit()

    #   load everything from SQL once  

    def _load_data(self):
        # player stats come from the Player table (HP_Max and AP_Max)
        pid, hp_max, ap_max = self._q("SELECT Player_ID, HP_Max, AP_Max FROM Player")[0]
        self.player = {"id": pid, "name": PLAYER_NAME, "hp_max": hp_max, "ap_max": ap_max}

        # the case story is stored in one column as "Title, details..."
        # so we split it at the first comma into a title and the rest
        case_id, text = self._q("SELECT Case_ID, Case_Details FROM Cases")[0]
        title, _, details = text.partition(", ")
        self.case = {"id": case_id, "name": title, "details": " ".join(details.split())}

        # room code -> room info (sorted by code so the travel menu is always in the same order)
        self.locations = {}
        for code, name in self._q("SELECT Location_Code, Location_Name FROM Locations ORDER BY Location_Code"):
            self.locations[code] = {"code": code, "name": name}

        # containers (the trash can, lockers) and which clue is locked inside each one
        # the join connects Containers to Interactables because only Interactables knows the room
        self.interactables = {}
        locked = {}  # clue id -> container entity id
        for eid, name, loc, clue in self._q(
                """SELECT Containers.Entity_ID, Containers.Container_Name,
                          Interactables.Location_Code, Containers.Contained_Clues
                   FROM Containers
                   JOIN Interactables ON Containers.Entity_ID = Interactables.Entity_ID
                   ORDER BY Containers.Entity_ID"""):
            self.interactables[eid] = {"entity_id": eid, "name": name, "type": "Container", "location": loc}
            locked[clue] = eid

        # every clue, with the container it is hidden in (None if it is just lying around)
        self.clues = {}
        for cid, name, desc, ctype, loc in self._q(
                "SELECT Clue_ID, Clue_Name, Clue_Description, Clue_Type, Location_Code FROM Clues ORDER BY Clue_ID"):
            self.clues[cid] = {"clue_id": cid, "name": name, "description": " ".join(desc.split()),
                               "type": ctype, "location": loc,
                                "requires_interactable": locked.get(cid) or CONTAINER_CLUES.get(cid)}

        # deductions are played in Deduction_ID order
        self.deductions = []
        for order, (did, full) in enumerate(
                self._q("SELECT Deduction_ID, Full_Sentence FROM Deductions ORDER BY Deduction_ID"), 1):
            # the clues the player must pick are stored in the Deduction_Clues table
            required = [r[0] for r in self._q(
                "SELECT Clue_ID FROM Deduction_Clues WHERE Deduction_ID = ?", (did,))]
            self.deductions.append({
                "deduction_id": did,
                "order": order,
                # the (Words in brackets) become a blank, and the full version just loses the brackets
                "statement": re.sub(r"\([^)]*\)", "___", full),
                "full": re.sub(r"[()]", "", full),
                "required_clues": required,
            })

    # checks  

    def _spend_ap(self, action):
        # this just checks if the player has enough AP before letting the action happen
        cost = self.AP_COST[action]
        if self.ap < cost:
            raise GameError(f"Not enough AP. {action} costs {cost} AP.")
        self.ap -= cost

    def _require_case(self):
        if not self.active_case:
            raise GameError("Accept the case first.")

    def _require_location(self):
        if self.location is None:
            raise GameError("Travel to a room first.")

    def guard_trusts(self):
        # Hyde trusts the player once enough deductions are solved
        return len(self.completed) >= GATE_DEDUCTIONS

    def _check_guard(self, entity_id=None, clue_id=None):
        # stops the player (before any AP is spent) if they go for something Hyde guards too early
        guarded = entity_id in GATED_CONTAINERS or clue_id in GATED_CLUES
        if guarded and not self.guard_trusts():
            raise GuardBlocked(HYDE_BLOCKED)

    # ---------- actions ----------

    def status(self):
        # everything the status bar at the top of the menu needs
        return {
            "name": self.player["name"],
            "hp": self.hp, "hp_max": self.player["hp_max"],
            "ap": self.ap, "ap_max": self.player["ap_max"],
            "case": self.case["name"] if self.active_case else None,
            "location": self.locations[self.location]["name"] if self.location else None,
            "clues": len(self.collected),
            "deductions": len(self.completed),
            "deductions_total": len(self.deductions),
            "solved": self.solved,
        }

    def accept_case(self):
        if self.solved:
            return "This case is already solved."
        self.active_case = True
        return f"Accepted case: {self.case['name']}\n{self.case['details']}"

    def list_locations(self):
        self._require_case()
        return list(self.locations.values())

    def travel(self, code):
        # ok so this makes sure you can only move to rooms that actually exist in the case
        self._require_case()
        if code not in self.locations:
            raise GameError("Unknown room.")
        if self.location == code:
            return f"You are already in {self.locations[code]['name']}."
        self._spend_ap("travel")
        self.location = code
        # saves the room to the Travels table (INSERT OR IGNORE so a room is only saved the first time)
        self._save("INSERT OR IGNORE INTO Travels (Player_ID, Location_Code) VALUES (?, ?)",
                   (self.player["id"], code))
        return f"You travel to {self.locations[code]['name']}."

    def inspect_room(self):
        # this is what lets the game show what clues and objects are inside the current room
        self._require_case()
        self._require_location()
        clues = []
        for clue in self.clues.values():
            if clue["location"] != self.location:
                continue
            req = clue["requires_interactable"]
            # some clues stay hidden until you interact with something first, like the trash can
            hidden = bool(req and req not in self.used_interactables)
            clues.append({
                "clue_id": clue["clue_id"],
                "name": "Hidden clue" if hidden else clue["name"],
                "type": clue["type"],
                "collected": clue["clue_id"] in self.collected,
                "hidden": hidden,
                # guarded by Hyde until the player has earned his trust
                "blocked": clue["clue_id"] in GATED_CLUES and not self.guard_trusts(),
            })
        interactions = []
        for item in self.interactables.values():
            if item["location"] == self.location:
                interactions.append({
                    "entity_id": item["entity_id"],
                    "name": item["name"],
                    "type": item["type"],
                    "used": item["entity_id"] in self.used_interactables,
                    "blocked": item["entity_id"] in GATED_CONTAINERS and not self.guard_trusts(),
                })
        return {"location": self.locations[self.location]["name"],
                "clues": clues, "interactables": interactions}

    def search(self):
        # searching gives you one clue at a time from the room if there is still something to find
        self._require_case()
        self._require_location()
        candidates = []
        for clue in self.clues.values():
            # skip clues from other rooms and clues you already have
            if clue["location"] != self.location or clue["clue_id"] in self.collected:
                continue
            # Hyde won't let you near the guarded clues until he trusts you
            if clue["clue_id"] in GATED_CLUES and not self.guard_trusts():
                continue
            # a clue locked in a container can't be found until that container is broken
            req = clue["requires_interactable"]
            if req and req not in self.used_interactables:
                continue
            candidates.append(clue)
        if not candidates:
            # nothing to find, so no AP is spent
            return {"message": "You find nothing else here."}
        self._spend_ap("search")
        clue = sorted(candidates, key=lambda x: x["clue_id"])[0]
        self.collected.append(clue["clue_id"])
        # Collects table: remember which clues the player has found
        self._save("INSERT OR IGNORE INTO Collects (Clue_ID, Player_ID) VALUES (?, ?)",
                   (clue["clue_id"], self.player["id"]))
        return {"message": f"Clue found: {clue['name']}", "clue": clue}

    def interact(self, entity_id):
        # this handles things the player can directly interact with like containers
        self._require_case()
        self._require_location()
        item = self.interactables.get(entity_id)
        if not item:
            raise GameError("Unknown interactable.")
        if item["location"] != self.location:
            raise GameError("That object is not in this room.")
        self._check_guard(entity_id=entity_id)
        if entity_id in self.used_interactables:
            return f"{item['name']} has already been used."
        self._spend_ap("interact")
        self.used_interactables.add(entity_id)
        # mark it as broken in the database so its clue can be searched for
        self._save("UPDATE Containers SET Is_Broken = 1 WHERE Entity_ID = ?", (entity_id,))
        return f"You break {item['name']}. Something inside may now be searchable."

    def examine(self, clue_id):
        # lets the player pick a SPECIFIC clue in the room (confront a person, inspect an object)
        # only a clue they don't have yet costs AP, so re-reading something is free
        self._require_case()
        self._require_location()
        clue = self.clues.get(clue_id)
        if not clue or clue["location"] != self.location:
            raise GameError("That isn't in this room.")
        self._check_guard(clue_id=clue_id)
        # a clue locked in a container can't be reached until that container is broken
        req = clue["requires_interactable"]
        if req and req not in self.used_interactables:
            raise GameError("You can't reach that yet.")
        if clue_id in self.collected:
            return {"clue": clue, "new": False}
        self._spend_ap("search")
        self.collected.append(clue_id)
        # Collects table: remember which clues the player has found
        self._save("INSERT OR IGNORE INTO Collects (Clue_ID, Player_ID) VALUES (?, ?)",
                   (clue_id, self.player["id"]))
        return {"clue": clue, "new": True}

    def collected_clues(self):
        # the journal: every clue the player has found, in the order they found them
        return [self.clues[x] for x in self.collected]

    def available_deductions(self):
        # deductions have to be done in order so later ones stay locked first
        next_order = len(self.completed) + 1
        return [{
            "deduction_id": d["deduction_id"],
            "order": d["order"],
            "statement": d["statement"],
            "blanks": len(d["required_clues"]),  # one blank per clue the player has to pick
            "completed": d["deduction_id"] in self.completed,
            "locked": d["order"] > next_order and d["deduction_id"] not in self.completed,
        } for d in self.deductions]

    def next_deduction(self):
        # the one deduction the player can work on right now (None if all are done)
        for d in self.available_deductions():
            if not d["completed"]:
                return d
        return None

    def attempt_deduction(self, deduction_id, clue_ids):
        # ok so this checks if the clues the player picked match the clues needed for the deduction
        self._require_case()
        target = next((d for d in self.deductions if d["deduction_id"] == deduction_id), None)
        if not target:
            raise GameError("Unknown deduction.")
        if deduction_id in self.completed:
            return {"correct": True, "message": "Deduction already completed."}

        # deductions are done in order, so only the next one is allowed
        next_order = len(self.completed) + 1
        if target["order"] != next_order:
            raise GameError(f"You must solve Deduction {next_order} first.")

        submitted = {int(x) for x in clue_ids}

        # makes it so you cannot magically use a clue you never actually found
        unavailable = submitted - set(self.collected)
        if unavailable:
            raise GameError(f"You do not have clue(s): {sorted(unavailable)}")

        # compare what the player picked with what the Deduction_Clues table says is right
        required = set(target["required_clues"])
        wrong = submitted - required
        missing = required - submitted
        if wrong or missing:
            return {"correct": False,
                    "message": f"That doesn't fit: {len(wrong)} wrong clue(s), {len(missing)} missing clue(s)."}

        self.completed.add(deduction_id)
        # Completes table: remember which deductions the player finished
        self._save("INSERT OR IGNORE INTO Completes (Player_ID, Deduction_ID) VALUES (?, ?)",
                   (self.player["id"], deduction_id))

        # once every deduction is done the case is finally marked as solved
        if len(self.completed) == len(self.deductions):
            self.solved = True
            self.active_case = False
            # save that the player solved the case and mark the case as completed
            self._save("INSERT OR IGNORE INTO Solves (Player_ID, Case_ID) VALUES (?, ?)",
                       (self.player["id"], self.case["id"]))
            self._save("UPDATE Cases SET Is_Completed = 1 WHERE Case_ID = ?", (self.case["id"],))
            return {"correct": True, "case_solved": True,
                    "message": f"Correct! {target['full']}\nFinal deduction complete. CASE SOLVED."}
        result = {"correct": True, "case_solved": False,
                  "message": f"Correct! {target['full']}"}
        # the last deduction Hyde wanted is done, so he trusts the player now (main.py prints these lines)
        if len(self.completed) == GATE_DEDUCTIONS:
            result["dialogue"] = HYDE_TRUST
        return result

    def rest(self):
        # resting is free and refills all AP, so the player can never get stuck
        self.ap = self.player["ap_max"]
        return f"AP restored to {self.ap}/{self.player['ap_max']}."