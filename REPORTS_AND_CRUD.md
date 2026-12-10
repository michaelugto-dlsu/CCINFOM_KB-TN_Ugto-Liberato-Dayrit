# Notes for our reports and CRUD mapping

These are the results from an automated run where the whole case was solved in a temporary database. We can use them as sample report outputs, but we still need actual people to playtest the game.

## Case progress
This lets us see how far the player got and if they actually solved the case.

| Player_ID | Case_ID | Clues_Found | Total_Clues | Deductions_Done | Total_Deductions | Deduction_Percent | Case_Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1001 | 14 | 14 | 9 | 9 | 100.0 | Solved |

## Room progress
This shows which rooms the player went to and if there are still clues they missed.

| Player_ID | Location_Name | Visited | Total_Clues | Clues_Found | Clues_Left |
| --- | --- | --- | --- | --- | --- |
| 1 | Pre-Colonial Exhibit | Yes | 5 | 5 | 0 |
| 1 | Security Office | Yes | 6 | 6 | 0 |
| 1 | Bathroom | Yes | 2 | 2 | 0 |
| 1 | Front Desk | Yes | 1 | 1 | 0 |

## Clue types
This separates the clues into evidence and testimonies so we can see how many of each the player found.

| Player_ID | Clue_Type | Available | Collected |
| --- | --- | --- | --- |
| 1 | Evidence | 8 | 8 |
| 1 | Testimony | 6 | 6 |

## Deduction status
This just tells us which deductions the player has finished and which ones are still pending.

| Player_ID | Deduction_ID | Status |
| --- | --- | --- |
| 1 | 7001 | Completed |
| 1 | 7002 | Completed |
| 1 | 7003 | Completed |
| 1 | 7004 | Completed |
| 1 | 7005 | Completed |
| 1 | 7006 | Completed |
| 1 | 7007 | Completed |
| 1 | 7008 | Completed |
| 1 | 7009 | Completed |

All 4 queries are in `SQL_FIles/KBTN_queries.sql`. For our actual demo, run `python reports.py` after playing and before opening the game again.

## Gameplay CRUD mapping

| Action | SQL operation | Table(s) / notes |
| --- | --- | --- |
| Launch game | CREATE TABLE, INSERT, SELECT | Recreates the local database from the original schema and case data; loads game content |
| Accept case | None | Uses loaded case data; acceptance itself is in memory |
| Travel to a room | INSERT OR IGNORE | Travels |
| Look around / view journal / view deductions | None at display time | Uses data previously read from SQL and current in-memory state |
| Confront person / inspect new clue | INSERT OR IGNORE | Collects |
| Break container | UPDATE | Containers.Is_Broken |
| Solve deduction | INSERT OR IGNORE | Completes |
| Solve final deduction | INSERT OR IGNORE, UPDATE | Completes, Solves, Cases.Is_Completed |
| Rest | None | AP is in memory |
| Run reports | SELECT | Joins and aggregate functions in KBTN_queries.sql |

We dont have a separate DELETE action or save/load feature. When the game starts again it recreates the database file, which is not the same as using SQL DELETE. This is why we need to run the reports first.

## Still needed for the final documentation

- Get screenshots of the actual game and reports and label what SQL operations are happening.
- Make sure the ERD, relational model and data dictionary match our latest SQL.
- Get 2–3 people to playtest 3–5 tasks, like travelling to a room, getting a testimony, breaking the trash can, unlocking the lockers and solving the case. Write down what happened and whether each task passed or failed.

The automated tests are separate from actual playtesting.
