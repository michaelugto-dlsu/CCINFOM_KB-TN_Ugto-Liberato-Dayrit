import sqlite3
from pathlib import Path
from game import find_sql_folder


def run_reports(db):
    # ok so each query in the sql file is basically its own report
    sql = (Path(find_sql_folder()) / 'KBTN_queries.sql').read_text(encoding='utf-8')
    results = []
    query = ''
    for line in sql.splitlines(keepends=True):
        query += line
        # wait until the whole query is read before running it
        if sqlite3.complete_statement(query):
            cursor = db.execute(query)
            results.append(([c[0] for c in cursor.description], cursor.fetchall()))
            query = ''
    return results


def print_reports(db):
    # just prints the column names and the results underneath
    for title, (columns, rows) in zip(
        ('Case progress', 'Room progress', 'Clue types', 'Deduction status'), run_reports(db)
    ):
        print('\n' + title)
        print(' | '.join(columns))
        for row in rows:
            print(' | '.join(str(value) for value in row))


if __name__ == '__main__':
    path = Path(__file__).with_name('game.db')
    if not path.exists():
        raise SystemExit('Run main.py first to create the database.')
    # opens the db as read only so checking the reports doesnt reset our progress
    db = sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)
    try:
        print_reports(db)
    finally:
        db.close()
