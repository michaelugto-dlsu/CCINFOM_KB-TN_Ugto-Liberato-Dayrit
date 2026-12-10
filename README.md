# Kick Butts, Take Names

This is da current playable backend prototype for our game.

## How to run it

Open a terminal inside the project folder and run:

```bash
python main.py
```

You do not need to install any extra packages for this version. Just use Python 3 and keep the `SQL_FIles` folder in the project.

## Whats already working

The current version already lets you:

- accept the case
- move between different rooms
- use AP when doing actions
- inspect rooms and clues
- collect clues
- view clue descriptions
- use character clues with their testimonies
- interact with containers
- break/open the trash can
- reveal the Laxative Container after opening the trash can
- collect evidence like the Broken Glass, Artifact, Snack Tray, Lockers, Alarm Switch, and Baton
- view deductions
- solve deductions in order
- check if the clues used for a deduction are correct
- finish the case after completing all deductions

Hyde wont let us access the lockers until we finish the first 5 deductions. If we run out of AP we can just rest. HP is shown but combat isnt implemented.

## About the SQL database

ryan:
update added the sql via sqlite3 and os

When we run the game, Python uses our original SQL files to create `game.db`. This is where our clues, visited rooms and finished deductions get recorded.

The game starts from scratch each time we run `main.py` since we're just playing it in one session for the demo.

## Main files

`main.py`
- runs the game
- shows the menu
- lets the player choose actions

`game.py`
- contains most of the actual game logic
- handles movement, AP, clue collection, interactions, deductions, and case completion
- connects to SQLite

`test_game.py`
- basic tests to make sure the main systems are working

`SQL_FIles/`
- our original SQL files and the new report queries

`reports.py`
- runs the report queries and prints the results

`REPORTS_AND_CRUD.md`
- sample report outputs and notes for our documentation

## Checking the reports

After playing the game, run:

```bash
python reports.py
```

This just reads the database from our last playthrough and shows how far we got. Run it before opening `main.py` again or the game will reset the database.

## Testing

```bash
python test_game.py
```

The tests use temporary databases so they wont mess with our actual demo progress.
