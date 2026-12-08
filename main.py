from game import Game, GameError

def status_line(g):
    s = g.status()
    print("\n" + "=" * 68)
    print(f"{s['name']} | HP {s['hp']}/{s['hp_max']} | AP {s['ap']}/{s['ap_max']}")
    print(f"Case: {s['case'] or 'None'} | Room: {s['location'] or 'None'} | "
          f"Clues: {s['clues']} | Deductions: {s['deductions']}/8")
    print("=" * 68)

def main():
    # for now this loads the temporary local data, later ill swap with the SQL version
    g = Game()
    print("KICK BUTTS, TAKE NAMES")
    print("Playable prototype - temporary local data until SQL is connected.")

    while True:
        status_line(g)
        print("""
1. Accept case
2. List rooms
3. Travel
4. Inspect room
5. Search room
6. Interact with object
7. View collected clues
8. View deductions
9. Attempt deduction
10. Restore AP
0. Quit
""")
        choice = input("Choose: ").strip()
        try:
            if choice == "0":
                break
            elif choice == "1":
                print(g.accept_case())
            elif choice == "2":
                for x in g.list_locations():
                    print(f"{x['code']} - {x['name']}")
            elif choice == "3":
                print(g.travel(input("Room code: ")))
            elif choice == "4":
                # this prints out everything the player can currently see in the room
                room = g.inspect_room()
                print(f"\nROOM: {room['location']}")
                print("Clues:")
                for c in room["clues"]:
                    state = "COLLECTED" if c["collected"] else ("HIDDEN" if c["hidden"] else "AVAILABLE")
                    print(f"  [{c['clue_id']}] {c['name']} ({c['type']}) - {state}")
                print("Interactables:")
                for i in room["interactables"]:
                    state = "USED" if i["used"] else "AVAILABLE"
                    print(f"  [{i['entity_id']}] {i['name']} ({i['type']}) - {state}")
            elif choice == "5":
                r = g.search()
                print(r["message"])
                if "clue" in r:
                    print("Description:", r["clue"]["description"])
            elif choice == "6":
                print(g.interact(int(input("Entity ID: "))))
            elif choice == "7":
                clues = g.collected_clues()
                if not clues:
                    print("No clues yet.")
                for c in clues:
                    print(f"\n[{c['clue_id']}] {c['name']} ({c['type']})")
                    print(c["description"])
            elif choice == "8":
                for d in g.available_deductions():
                    state = "DONE" if d["completed"] else ("LOCKED" if d["locked"] else "OPEN")
                    print(f"{d['order']}. {d['statement']} [{state}] (ID {d['deduction_id']})")
            elif choice == "9":
                # player types the clue IDs they think complete the current deduction
                did = int(input("Deduction ID: "))
                raw = input("Clue IDs separated by commas: ")
                ids = [int(x.strip()) for x in raw.split(",") if x.strip()]
                print(g.attempt_deduction(did, ids)["message"])
            elif choice == "10":
                print(g.rest())
            else:
                print("Invalid choice.")
        except (GameError, ValueError) as e:
            print("Cannot do that:", e)

if __name__ == "__main__":
    main()
