from game import Game, GameError

g = Game()
assert "Accepted case" in g.accept_case()
g.travel("GALLERY")
g.search()
g.search()
g.search()

try:
    g.attempt_deduction(2, [3])
    raise AssertionError("Deduction ordering failed")
except GameError:
    pass

assert g.attempt_deduction(1, [1])["correct"] is True

g.rest()
g.travel("STAFF")
room = g.inspect_room()
assert [x for x in room["clues"] if x["clue_id"] == 9][0]["hidden"] is True
g.interact(100)
room = g.inspect_room()
assert [x for x in room["clues"] if x["clue_id"] == 9][0]["hidden"] is False

print("All playable prototype tests passed.")
