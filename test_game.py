import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from game import Game, GameError, GuardBlocked
from main import build_menu, look_around, attempt_deduction
from reports import run_reports


def collect_available(g):
    # basically go room by room and get whatever clues we can access rn
    for code in g.locations:
        g.rest()
        g.travel(code)
        for box in g.inspect_room()['interactables']:
            if not box['used'] and not box['blocked']:
                g.rest()
                g.interact(box['entity_id'])
        for clue in g.inspect_room()['clues']:
            if not clue['hidden'] and not clue['blocked']:
                g.rest()
                g.examine(clue['clue_id'])


def solve_next(g):
    # gets the actual answer from the game data so we can test the next deduction
    d = g.next_deduction()
    target = next(x for x in g.deductions if x['deduction_id'] == d['deduction_id'])
    return g.attempt_deduction(d['deduction_id'], target['required_clues'])


def play_case(g):
    g.accept_case()
    collect_available(g)
    # we need to get the first 5 right before Hyde lets us get to the lockers
    for _ in range(5):
        assert solve_next(g)['correct']
    collect_available(g)
    while not g.solved:
        assert solve_next(g)['correct']


class GameTests(unittest.TestCase):
    def setUp(self):
        # uses a temporary db for each test so it doesnt mess with our actual game
        self.g = Game(':memory:')
        self.addCleanup(self.g.db.close)

    def test_database(self):
        g = self.g
        self.assertEqual(g.db.execute('PRAGMA foreign_keys').fetchone(), (1,))
        self.assertEqual(g.db.execute('PRAGMA foreign_key_check').fetchall(), [])
        self.assertEqual(g.db.execute('PRAGMA integrity_check').fetchone(), ('ok',))
        self.assertEqual((len(g.locations), len(g.clues), len(g.deductions)), (4, 14, 9))
        self.assertEqual(g.collected, [])
        self.assertEqual(g.completed, set())
        self.assertFalse(g.solved)
        # checks if the db actually rejects an id that doesnt exist
        with self.assertRaises(sqlite3.IntegrityError):
            g.db.execute('INSERT INTO Travels VALUES (?, ?)', (99999, 2001))
        g.db.rollback()

    def test_ap_and_invalid_actions(self):
        g = self.g
        with self.assertRaises(GameError):
            g.travel(2001)
        g.accept_case()
        with self.assertRaises(GameError):
            g.travel(99999)
        self.assertEqual(g.ap, 10)
        g.travel(2001)
        self.assertEqual(g.ap, 9)
        g.travel(2001)
        self.assertEqual(g.ap, 9)
        with self.assertRaises(GameError):
            g.examine(6001)
        # see if the game stops us from doing stuff when we run out of AP
        g.ap = 0
        with self.assertRaises(GameError):
            g.examine(6004)
        g.rest()
        g.examine(6004)
        ap = g.ap
        self.assertFalse(g.examine(6004)['new'])
        self.assertEqual(g.ap, ap)
        self.assertEqual(g.db.execute('SELECT COUNT(*) FROM Collects').fetchone(), (1,))

    def test_trash_can(self):
        g = self.g
        g.accept_case()
        g.travel(2003)
        with self.assertRaises(GameError):
            g.examine(6009)
        g.interact(3009)
        self.assertTrue(g.examine(6009)['new'])
        self.assertTrue(g.examine(6014)['new'])
        self.assertEqual(g.db.execute('SELECT Is_Broken FROM Containers WHERE Entity_ID=3009').fetchone(), (1,))

    def test_guard_and_deductions(self):
        g = self.g
        g.accept_case()
        g.travel(2002)
        ap = g.ap
        with self.assertRaises(GuardBlocked):
            g.interact(3007)
        self.assertEqual(g.ap, ap)
        with self.assertRaises(GameError):
            g.attempt_deduction(7002, [6002])
        with self.assertRaises(GameError):
            g.attempt_deduction(7001, [6004])
        collect_available(g)
        self.assertFalse(g.attempt_deduction(7001, [6002])['correct'])
        for _ in range(4):
            self.assertTrue(solve_next(g)['correct'])
        # Hyde should still be blocking us after only 4 deductions
        self.assertFalse(g.guard_trusts())
        self.assertIn('dialogue', solve_next(g))
        self.assertTrue(g.guard_trusts())
        collect_available(g)
        self.assertTrue({6008, 6012, 6011, 6013}.issubset(g.collected))

    def test_full_case(self):
        g = self.g
        play_case(g)
        self.assertTrue(g.solved)
        self.assertEqual(len(g.collected), 14)
        self.assertEqual(len(g.completed), 9)
        self.assertEqual(len(g.used_interactables), 3)
        # check the actual sql records too, not just what the game displays
        for table, count in [('Travels', 4), ('Collects', 14), ('Completes', 9), ('Solves', 1)]:
            self.assertEqual(g.db.execute('SELECT COUNT(*) FROM ' + table).fetchone(), (count,))
        self.assertEqual(g.db.execute('SELECT Is_Completed FROM Cases').fetchone(), (1,))

    def test_demo_database(self):
        # we can still check the db after the demo but reopening the game should reset it
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'test.db'
            g = Game(path)
            try:
                play_case(g)
            finally:
                g.db.close()
            with sqlite3.connect(path) as db:
                self.assertEqual(run_reports(db)[0][1][0], (1, 1001, 14, 14, 9, 9, 100.0, 'Solved'))
            db.close()
            g = Game(path)
            try:
                self.assertFalse(g.active_case)
                self.assertFalse(g.solved)
                self.assertEqual(g.collected, [])
                self.assertEqual(g.completed, set())
                self.assertEqual(g.db.execute('SELECT COUNT(*) FROM Collects').fetchone(), (0,))
            finally:
                g.db.close()

    def test_reports(self):
        g = self.g
        # compare the reports before and after finishing the case
        before = run_reports(g.db)
        self.assertEqual(before[0][1][0], (1, 1001, 0, 14, 0, 9, 0.0, 'Unsolved'))
        play_case(g)
        after = run_reports(g.db)
        self.assertEqual(after[0][1][0], (1, 1001, 14, 14, 9, 9, 100.0, 'Solved'))
        self.assertEqual(len(after[1][1]), 4)
        self.assertTrue(all(row[-1] == 0 for row in after[1][1]))
        self.assertEqual(sum(row[-1] for row in after[2][1]), 14)
        self.assertTrue(all(row[-1] == 'Completed' for row in after[3][1]))

    def test_menu_actions(self):
        g = self.g
        g.accept_case()
        g.travel(2001)
        room = g.inspect_room()
        visible = [c for c in room['clues'] if not c['hidden']]
        pick = next(i for i, c in enumerate(visible, 1) if c['clue_id'] == 6004)
        # pretend the player picked an option from the menu
        with patch('builtins.input', return_value=str(pick)), patch('builtins.print'):
            look_around(g)
        with patch('builtins.input', return_value='1'), patch('builtins.print'):
            attempt_deduction(g)
        self.assertIn(7001, g.completed)
        self.assertNotIn('New game', [label for label, _ in build_menu(g)])


if __name__ == '__main__':
    unittest.main(verbosity=2)
