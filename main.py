from core.game import Game

game_instance = None

def main():
    global game_instance
    game_instance = Game()
    game_instance.run()


if __name__ == "__main__":
    main()
