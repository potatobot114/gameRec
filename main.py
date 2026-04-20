from Game_Vibe_Generator import GameVibeGenerator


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


def main():
    # Retrieve missing-vibe games and print them to the console.
    missing_games = get_missing_games()
    print(missing_games)

if __name__ == "__main__":
    main()
