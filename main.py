from Game_Vibe_Generator import GameVibeGenerator
from Gemini_Manager import GeminiManager


def get_missing_games():
    # Return games that are missing a vibe description or vibe tag.
    generator = GameVibeGenerator()
    return generator.get_games_missing_vibe()


def load_game_vibe(game_id, game_title):
    # Load the vibe description and tag for one specific game.
    generator = GameVibeGenerator()
    return generator.load_game_vibe(game_id, game_title)


def update_game_vibe(game_id, game_title, vibe_desc, vibe_tag):
    # Update the vibe description and tag for one specific game.
    generator = GameVibeGenerator()
    return generator.update_game_vibe(game_id, game_title, vibe_desc, vibe_tag)


def _normalize_vibe_result(game_title, vibe_data):
    return {
        "game_title": vibe_data.get("game_title") or game_title,
        "vibe_desc": (vibe_data.get("vibe_description") or "").strip(),
        "vibe_tag": (vibe_data.get("vibe_tags") or "").strip(),
        "cultural_insight": (vibe_data.get("cultural_insight") or "").strip(),
    }


def fill_missing_game_vibes():
    # Find games with missing vibe data, fetch it from Gemini, and save it.
    missing_games = get_missing_games()
    gemini = GeminiManager("Game_Desc.json")
    results = []

    for game in missing_games:
        game_id = game.get("game_id")
        game_title = game.get("game_title")

        if not game_title:
            continue

        vibe_data = gemini.get_game_vibe_scout(game_title)
        if vibe_data.get("error"):
            results.append(
                {
                    "game_id": game_id,
                    "game_title": game_title,
                    "status": "error",
                    "error": vibe_data["error"],
                }
            )
            continue

        normalized = _normalize_vibe_result(game_title, vibe_data)
        vibe_desc = normalized["vibe_desc"]
        vibe_tag = normalized["vibe_tag"]

        if not vibe_desc or not vibe_tag:
            results.append(
                {
                    "game_id": game_id,
                    "game_title": game_title,
                    "status": "invalid_response",
                    "raw_result": vibe_data,
                }
            )
            continue

        is_updated = update_game_vibe(game_id, game_title, vibe_desc, vibe_tag)
        saved_record = load_game_vibe(game_id, game_title) if is_updated else None

        results.append(
            {
                "game_id": game_id,
                "game_title": game_title,
                "status": "updated" if is_updated else "not_found",
                "gemini_result": normalized,
                "saved_record": saved_record,
            }
        )

    updated_count = sum(1 for item in results if item["status"] == "updated")
    error_count = sum(1 for item in results if item["status"] == "error")
    invalid_count = sum(1 for item in results if item["status"] == "invalid_response")

    return {
        "total_missing": len(missing_games),
        "updated_count": updated_count,
        "error_count": error_count,
        "invalid_count": invalid_count,
        "results": results,
    }


def main():
    # Fetch and save vibe data for every game that is missing it.
    summary = fill_missing_game_vibes()
    print(
        f"Processed {summary['total_missing']} missing games. "
        f"Updated: {summary['updated_count']}, "
        f"Errors: {summary['error_count']}, "
        f"Invalid responses: {summary['invalid_count']}."
    )

    for item in summary["results"]:
        print(f"\n[{item['status']}] {item.get('game_title', 'Unknown Title')}")
        if item["status"] == "updated" and item.get("saved_record"):
            print(f"vibe_tag: {item['saved_record'].get('vibe_tag', '')}")
            print(f"vibe_desc: {item['saved_record'].get('vibe_desc', '')}")
        elif item["status"] == "error":
            print(f"error: {item.get('error', '')}")
        elif item["status"] == "invalid_response":
            print(f"raw_result: {item.get('raw_result', {})}")

if __name__ == "__main__":
    main()
