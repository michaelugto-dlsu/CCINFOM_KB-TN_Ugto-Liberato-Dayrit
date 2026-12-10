from game import Game, GameError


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


def attempt_deduction(g):
    # shows the next deduction sentence and lets the player fill in each blank
    d = g.next_deduction()  # deductions are done in order, so there is only ever one to try
    if d is None:
        print("Every deduction is already done.")
        return
    clues = g.collected_clues()
    if not clues:
        print("You have no clues yet.")
        return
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
    print(g.attempt_deduction(d["deduction_id"], chosen)["message"])


def main():
    # all the data and rules live in game.py, which loads everything from the SQL files
    g = Game()
    print("=== KICK BUTTS, TAKE NAMES ===")

    # keeps showing the menu until the case is solved (or the player quits)
    while True:
        status_line(g)
        print("""
1. Accept case
2. Travel
3. Inspect room
4. Search room
5. Interact with object
6. View collected clues
7. View deductions
8. Attempt next deduction
9. Rest (restore AP)
0. Quit
""")
        choice = input("Choose: ").strip()
        # GameError = a rule was broken (not enough AP, no case yet...), ValueError = bad input
        # either way we just print the reason and show the menu again
        try:
            if choice == "0":
                print("Thanks for playing!")
                break
            elif choice == "1":
                print(g.accept_case())
            elif choice == "2":
                # lets the player pick another room to move to
                rooms = g.list_locations()
                pick = choose("Go to > ", [r["name"] for r in rooms])
                if pick is not None:
                    print(g.travel(rooms[pick]["code"]))
            elif choice == "3":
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
            elif choice == "4":
                # searching finds one new clue at a time and shows its description
                r = g.search()
                print(r["message"])
                if "clue" in r:
                    print("Description:", r["clue"]["description"])
            elif choice == "5":
                # lets the player pick something in the room to break (the trash can, lockers...)
                items = g.inspect_room()["interactables"]
                if not items:
                    print("Nothing to interact with here.")
                else:
                    pick = choose("Interact with > ", [i["name"] for i in items])
                    if pick is not None:
                        print(g.interact(items[pick]["entity_id"]))
            elif choice == "6":
                # the journal: every clue the player has found so far
                clues = g.collected_clues()
                if not clues:
                    print("No clues yet.")
                for c in clues:
                    print(f"\n[{c['name']}] ({c['type']})")
                    print(c["description"])
            elif choice == "7":
                # every deduction with its state: DONE, OPEN (next one to solve) or LOCKED
                for d in g.available_deductions():
                    state = "DONE" if d["completed"] else ("LOCKED" if d["locked"] else "OPEN")
                    print(f"{d['order']}. {d['statement']} [{state}]")
            elif choice == "8":
                attempt_deduction(g)
                # the last deduction was just solved, so the game is over
                if g.solved:
                    print("\n*** CASE SOLVED! Rob Burns is the thief. ***")
                    break
            elif choice == "9":
                print(g.rest())
            else:
                print("Invalid choice.")
        except (GameError, ValueError) as e:
            print("Cannot do that:", e)


if __name__ == "__main__":
    main()