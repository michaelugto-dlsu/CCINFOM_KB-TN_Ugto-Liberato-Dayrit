import json
from pathlib import Path

class GameError(Exception):
    pass

class Game:
    AP_COST = {"travel": 1, "search": 1, "interact": 1}

    def __init__(self, data_path=None):
        path = Path(data_path or Path(__file__).with_name("mock_data.json"))
        self.data = json.loads(path.read_text(encoding="utf-8"))
        self.player = self.data["player"]
        self.case = self.data["case"]
        self.locations = {x["code"]: x for x in self.data["locations"]}
        self.clues = {x["clue_id"]: x for x in self.data["clues"]}
        self.interactables = {x["entity_id"]: x for x in self.data["interactables"]}
        self.deductions = sorted(self.data["deductions"], key=lambda x: x["order"])

        # ok so these are basically the player's current stats while the game is running
        self.hp = self.player["hp_max"]
        self.ap = self.player["ap_max"]
        self.active_case = False
        self.location = None
        self.collected = set()
        self.completed = set()
        self.used_interactables = set()
        self.solved = False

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
        if not self.location:
            raise GameError("Travel to a room first.")

    def status(self):
        return {
            "name": self.player["name"],
            "hp": self.hp, "hp_max": self.player["hp_max"],
            "ap": self.ap, "ap_max": self.player["ap_max"],
            "case": self.case["name"] if self.active_case else None,
            "location": self.location,
            "clues": len(self.collected),
            "deductions": len(self.completed),
            "solved": self.solved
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
        code = code.strip().upper()
        if code not in self.locations:
            raise GameError("Unknown room.")
        if self.location == code:
            return f"You are already in {self.locations[code]['name']}."
        self._spend_ap("travel")
        self.location = code
        return f"You travel to {self.locations[code]['name']}."

    def inspect_room(self):
        # this is what lets the game show what clues and objects are inside the current room
        self._require_case()
        self._require_location()
        clues = []
        for clue in self.clues.values():
            if clue["location"] != self.location:
                continue
            req = clue.get("requires_interactable")
            # some clues stay hidden until you interact with something first, like the trash can
            hidden = bool(req and req not in self.used_interactables)
            clues.append({
                "clue_id": clue["clue_id"],
                "name": "Hidden clue" if hidden else clue["name"],
                "type": clue["type"],
                "collected": clue["clue_id"] in self.collected,
                "hidden": hidden
            })
        interactions = []
        for item in self.interactables.values():
            if item["location"] == self.location:
                interactions.append({
                    "entity_id": item["entity_id"],
                    "name": item["name"],
                    "type": item["type"],
                    "used": item["entity_id"] in self.used_interactables
                })
        return {
            "location": self.locations[self.location]["name"],
            "clues": clues,
            "interactables": interactions
        }

    def search(self):
        # searching gives you one clue at a time from the room if there is still something to find
        self._require_case()
        self._require_location()
        candidates = []
        for clue in self.clues.values():
            if clue["location"] != self.location or clue["clue_id"] in self.collected:
                continue
            req = clue.get("requires_interactable")
            if req and req not in self.used_interactables:
                continue
            candidates.append(clue)
        if not candidates:
            return {"message": "You find nothing else here."}
        self._spend_ap("search")
        clue = sorted(candidates, key=lambda x: x["clue_id"])[0]
        self.collected.add(clue["clue_id"])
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
        if entity_id in self.used_interactables:
            return f"{item['name']} has already been used."
        self._spend_ap("interact")
        self.used_interactables.add(entity_id)
        if item["type"].lower() == "container":
            return f"You break/open {item['name']}. Something inside may now be searchable."
        return f"You interact with {item['name']}."

    def collected_clues(self):
        return [self.clues[x] for x in sorted(self.collected)]

    def available_deductions(self):
        # deductions have to be done in order so later ones stay locked first
        next_order = len(self.completed) + 1
        out = []
        for d in self.deductions:
            out.append({
                "deduction_id": d["deduction_id"],
                "order": d["order"],
                "statement": d["statement"],
                "completed": d["deduction_id"] in self.completed,
                "locked": d["order"] > next_order and d["deduction_id"] not in self.completed
            })
        return out

    def attempt_deduction(self, deduction_id, clue_ids):
        # ok so this checks if the clues the player picked match the clues needed for the deduction
        self._require_case()
        target = next((d for d in self.deductions if d["deduction_id"] == deduction_id), None)
        if not target:
            raise GameError("Unknown deduction.")
        if deduction_id in self.completed:
            return {"correct": True, "message": "Deduction already completed."}

        next_order = len(self.completed) + 1
        if target["order"] != next_order:
            raise GameError(f"You must solve Deduction {next_order} first.")

        submitted = {int(x) for x in clue_ids}

        # makes it so you cannot magically use a clue you never actually found
        unavailable = submitted - self.collected
        if unavailable:
            raise GameError(f"You do not have clue(s): {sorted(unavailable)}")

        required = set(target["required_clues"])
        wrong = submitted - required
        missing = required - submitted
        if wrong or missing:
            return {
                "correct": False,
                "message": f"Incorrect deduction: {len(wrong)} wrong clue(s), {len(missing)} missing clue(s)."
            }

        self.completed.add(deduction_id)
        # once every deduction is done the case is finally marked as solved
        if len(self.completed) == len(self.deductions):
            self.solved = True
            self.active_case = False
            return {"correct": True, "case_solved": True,
                    "message": "Correct. Final deduction complete. CASE SOLVED."}
        return {"correct": True, "case_solved": False,
                "message": "Correct deduction. The next deduction is now available."}

    def rest(self):
        self.ap = self.player["ap_max"]
        return f"AP restored to {self.ap}/{self.player['ap_max']}."
