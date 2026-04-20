import json
from pathlib import Path


class GameVibeGenerator:
    def __init__(self, json_path="Game_Desc.json"):
        self.json_path = Path(json_path)

    def _is_empty(self, value):
        if value is None:
            return True
        if isinstance(value, str):
            return value.strip() == ""
        if isinstance(value, (list, dict)):
            return len(value) == 0
        return False

    def _load_data(self):
        if not self.json_path.exists():
            raise FileNotFoundError(f"File not found: {self.json_path}")

        with self.json_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _save_data(self, data):
        with self.json_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

    def get_games_missing_vibe(self):
        # Return the id and title for games that are missing a vibe description or tag.
        data = self._load_data()
        games = data.get("games", [])
        missing_games = []

        for game in games:
            if self._is_empty(game.get("vibe_desc")) or self._is_empty(game.get("vibe_tag")):
                missing_games.append(
                    {
                        "game_id": game.get("game_id"),
                        "game_title": game.get("game_title"),
                    }
                )

        return missing_games

    def load_game_vibe(self, game_id, game_title):
        # Load the saved vibe description and tag for one specific game.
        data = self._load_data()
        games = data.get("games", [])

        for game in games:
            if game.get("game_id") == game_id and game.get("game_title") == game_title:
                return {
                    "game_id": game.get("game_id"),
                    "game_title": game.get("game_title"),
                    "vibe_desc": game.get("vibe_desc"),
                    "vibe_tag": game.get("vibe_tag"),
                }

        return None

    def update_game_vibe(self, game_id, game_title, vibe_desc, vibe_tag):
        # Save a new vibe description and tag for one specific game.
        data = self._load_data()
        games = data.get("games", [])

        for game in games:
            if game.get("game_id") == game_id and game.get("game_title") == game_title:
                game["vibe_desc"] = vibe_desc
                game["vibe_tag"] = vibe_tag
                self._save_data(data)
                return True

        return False
