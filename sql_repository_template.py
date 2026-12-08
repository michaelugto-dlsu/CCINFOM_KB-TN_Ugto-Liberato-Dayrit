"""

When da SQL database is ready, query their tables here and
return the same dictionaries currently provided by mock_data.json.

The game logic in game.py should not need to change.
"""

class SQLRepository:
    def __init__(self, connection):
        # this is where the actual SQL will go later
        self.connection = connection

    def get_player(self):
        raise NotImplementedError

    def get_case(self):
        raise NotImplementedError

    def get_locations(self):
        raise NotImplementedError

    def get_clues(self):
        raise NotImplementedError

    def get_interactables(self):
        raise NotImplementedError

    def get_deductions(self):
        raise NotImplementedError
