import os   # put this at the very top of main.py with the other import
from game import Game, GameError, GuardBlocked


def status_line(g):
    # the bar at the top of every menu: name, HP, AP, case, room, clues and deductions
    s = g.status()
    print("\n" + "=" * 68)
    print(f"{s['name']} | HP {s['hp']}/{s['hp_max']} | AP {s['ap']}/{s['ap_max']}")
    print(f"Case: {s['case'] or 'None'} | Room: {s['location'] or 'None'} | "
          f"Clues: {s['clues']} | Deductions: {s['deductions']}/{s['deductions_total']}")
    print("=" * 68)


def choose(prompt, labels):
    # shows the options as a numbered list and returns the index the player picked
    # returns None if they typed 0 or something invalid, so the caller just goes back to the menu
    for i, label in enumerate(labels, 1):
        print(f"  {i}. {label}")
    print("  0. Back")
    pick = input(prompt).strip()
    if pick.isdigit() and 1 <= int(pick) <= len(labels):
        return int(pick) - 1
    return None


def clear():
    # wipes the screen so old menus don't pile up ("cls" on Windows, "clear" on Mac/Linux)
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    # gives the player time to read the result before the screen is cleared
    input("\nPress Enter to continue...")

# individual menu functions

def accept_case(g):
    print(g.accept_case())


def travel(g):
    # lets the player pick another room to move to
    rooms = g.list_locations()
    pick = choose("Go to > ", [r["name"] for r in rooms])
    if pick is not None:
        print(g.travel(rooms[pick]["code"]))


def inspect_room(g):
    # this prints out everything the player can currently see in the room
    room = g.inspect_room()
    print(f"\nROOM: {room['location']}")
    print("Clues:")
    for c in room["clues"]:
        state = "COLLECTED" if c["collected"] else ("HIDDEN" if c["hidden"] else "AVAILABLE")
        print(f"  {c['name']} ({c['type']}) - {state}")
    print("Interactables:")
    for i in room["interactables"]:
        print(f"  {i['name']} ({i['type']}) - {'USED' if i['used'] else 'AVAILABLE'}")


def search_room(g):
    # searching finds one new clue at a time and shows its description
    r = g.search()
    print(r["message"])
    if "clue" in r:
        print("Description:", r["clue"]["description"])


def interact(g):
    # lets the player pick something in the room to break (the trash can, lockers...)
    items = g.inspect_room()["interactables"]
    pick = choose("Interact with > ", [i["name"] for i in items])
    if pick is not None:
        print(g.interact(items[pick]["entity_id"]))

def look_around(g):
    # one list with everything in the room: people to confront, things to inspect, containers to break
    room = g.inspect_room()
    # a clue locked in a container stays hidden until you break that container
    clues = [c for c in room["clues"] if not c["hidden"]]
    boxes = [i for i in room["interactables"] if not i["used"]]

    print(f"\nYou look around the {room['location']}. What do you do?")
    labels = []
    for c in clues:
        # people (Testimony clues) are confronted, everything else is inspected
        verb = "Confront" if c["type"] == "Testimony" else "Inspect"
        labels.append(f"{verb} {c['name']}"
                      + ("  (already in journal)" if c["collected"] else "")
                      + ("  (guarded by Hyde)" if c["blocked"] else ""))
    for b in boxes:
        labels.append(f"Break {b['name']}" + ("  (guarded by Hyde)" if b["blocked"] else ""))
    if not labels:
        print("  (nothing here)")

    pick = choose("Choose > ", labels)
    if pick is None:
        return  # typed 0 or something invalid, so go back to the main menu

    if pick < len(clues):
        # they picked a clue: show it and save it to the journal
        r = g.examine(clues[pick]["clue_id"])
        print(f"\n[{r['clue']['name']}]\n{r['clue']['description']}")
        if r["new"]:
            print("(Added to your journal.)")
    else:
        # they picked a container: break it so its clue shows up
        box = boxes[pick - len(clues)]
        print(f"\n{g.interact(box['entity_id'])} Look around again.")


def journal(g):
    # the journal: every clue the player has found so far
    for c in g.collected_clues():
        print(f"\n[{c['name']}] ({c['type']})")
        print(c["description"])


def view_deductions(g):
    # every deduction with its state: DONE, OPEN (next one to solve) or LOCKED
    for d in g.available_deductions():
        state = "DONE" if d["completed"] else ("LOCKED" if d["locked"] else "OPEN")
        print(f"{d['order']}. {d['statement']} [{state}]")


def attempt_deduction(g):
    # shows the next deduction sentence and lets the player fill in each blank
    d = g.next_deduction()  # deductions are done in order, so there is only ever one to try
    clues = g.collected_clues()
    print(f"\nDeduction {d['order']} of {len(g.deductions)}:\n\n   {d['statement']}\n")
    names = [c["name"] for c in clues]
    chosen = []
    # player picks one clue from their journal for every blank in the sentence
    for n in range(1, d["blanks"] + 1):
        print(f"Which clue fills blank {n} of {d['blanks']}?")
        pick = choose("Your answer > ", names)
        if pick is None:
            return
        chosen.append(clues[pick]["clue_id"])
    # game.py checks if the picked clues are the right ones
    r = g.attempt_deduction(d["deduction_id"], chosen)
    print(r["message"])
    # some deductions trigger a character's dialogue 
    if "dialogue" in r:
        print()
        for line in r["dialogue"]:
            print(line)


def rest(g):
    print(g.rest())

#  actual menu building
def build_menu(g):
    # builds the list of options the player can use in their current state of play
    menu = []
    if not g.active_case:
        # only offered until the case is accepted
        menu.append(("Accept case", accept_case))
    else:
        menu.append(("Travel", travel))
        # these need the player to be standing in a room
        if g.location is not None:
            menu.append(("Look around", look_around))
        # these only make sense once the player has found at least one clue
        if g.collected:
            menu.append(("View collected clues", journal))
        menu.append(("View deductions", view_deductions))
        if g.collected:
            menu.append(("Attempt next deduction", attempt_deduction))
    # resting is pointless while AP is already full, so hide it
    if g.ap < g.player["ap_max"]:
        menu.append(("Rest (restore AP)", rest))
    return menu


def main():
    # all the data and rules live in game.py, which loads everything from the SQL files
    g = Game()
    print("=== KICK BUTTS, TAKE NAMES ===")

    # keeps showing the menu until the case is solved (or the player quits)
    while True:
        clear()   
        status_line(g)
        menu = build_menu(g)
        print()
        # the numbers are handed out here, so they always count 1, 2, 3... with no gaps
        for i, (label, _) in enumerate(menu, 1):
            print(f"{i}. {label}")
        print("0. Quit")
        choice = input("\nChoose: ").strip()
        if choice == "0":
            print("Thanks for playing!")
            break
        # GameError = a rule was broken (not enough AP...), ValueError = bad input
        # either way we just print the reason and show the menu again
        try:
            if choice.isdigit() and 1 <= int(choice) <= len(menu):
                menu[int(choice) - 1][1](g)  # run the function that goes with that option
            else:
                print("Invalid choice.")
        except GuardBlocked as e:
            # Hyde's line is the whole message, so no "Cannot do that" in front of it
            print(f"\n{e}")
        except (GameError, ValueError) as e:
            print("Cannot do that:", e)
        # the last deduction was just solved, so the game is over
        if g.solved:
            print("\n*** CASE SOLVED! Rob Burns is the thief. ***")
            break
        pause()      


if __name__ == "__main__":
    main()