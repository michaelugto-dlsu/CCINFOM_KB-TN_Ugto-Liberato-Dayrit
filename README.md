# Kick Butts, Take Names

This is da current playable backend prototype for our game.

For now, the game uses temporary local data so it can already be played and tested even if the SQL isnt done yet.

## How to run it

Open a terminal inside the project folder and run:

```bash
python main.py
```

You do not need to install any extra packages for this version.

## Whats already working

The current version already lets you:

- accept the case
- move between different rooms
- use AP when doing actions
- inspect and search rooms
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

## Temporary data

No SQL yet so im using temporary stuff

ryan:
update added the sql via sqlite3 and os

## About the SQL database


Right now, this version uses `mock_data.json` so the game can still work without the SQL database.

Once the SQL is ready, just replace the temporary local data with the actual database connection while keeping the gameplay logic in `game.py`.

So most of the game systems should not need to be rewritten.

## Main files

`main.py`
- runs the game
- shows the menu
- lets the player choose actions

`game.py`
- contains most of the actual game logic
- handles movement, AP, clue collection, interactions, deductions, and case completion

`mock_data.json`
- temporary game data
- will be replaced by data from SQL

`sql_repository_template.py`
- placeholder for the SQL 

`test_game.py`
- basic tests to make sure the main systems are working

## Current goal

The main goal of this version is just to make sure the gameplay systems and interactions already work while waiting for the actual SQL
