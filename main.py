from core.game import Game

game_instance: Game | None = None


def main(max_frames: int | None = None) -> None:
    global game_instance
    game_instance = Game()
    game_instance.run(max_frames)


if __name__ == "__main__":
    main()
