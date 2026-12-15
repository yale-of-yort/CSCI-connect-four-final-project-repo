from ai import pick_best_move
from connect_four import ConnectFourBoard


def choose_ai_player():
    """Ask for 1 or 2 players and return the AI's color, or None for two humans.

    Returning a color (not just True/False) lets the game loop compare it with
    current_player to know whose turn it is. It keeps asking until it gets 1 or 2.
    """
    while True:
        choice = input("1 player (vs. AI) or 2 players? Type 1 or 2: ").strip()
        if choice == '1':
            # Red always goes first, so giving the AI yellow lets the human start.
            return 'yellow'
        if choice == '2':
            return None
        print("Please type 1 or 2.")


def play_terminal_game():
    """Play in the terminal, against the AI or a second person, until someone wins or the board fills up."""
    game = ConnectFourBoard(6, 7)
    current_player = 'red'
    tilts_left = {'red': 1, 'yellow': 1}   # each player can tilt once per game
    # Same check ui.py uses: tilt only works if ConnectFourBoard has a tilt() method right now.
    can_tilt = hasattr(game, 'tilt')

    print("Connect Four! (3 = red, 2 = yellow, 0 = empty)")
    print("Type a column number from 1 to 7, or q to quit.")
    if can_tilt:
        print("Once per game you can type L or R instead, to tilt the board left or right.")
    ai_player = choose_ai_player()

    while True:
        print()
        game.print_board()
        print(" " + "  ".join(str(c) for c in range(1, game.cols + 1)))
        if can_tilt:
            print(f"Tilts left: red {tilts_left['red']}, yellow {tilts_left['yellow']}")

        if current_player == ai_player:
            # Turn the AI's move into a normal choice so it goes through the same checks as a human's.
            # +1 because ai.py counts columns from 0 but the game counts from 1.
            choice = str(pick_best_move(game, current_player) + 1)
            print(f"{current_player.capitalize()} (AI) plays column {choice}")
        else:
            choice = input(f"{current_player.capitalize()}, pick a column: ").strip().lower()

        # Let players quit
        if choice == 'q':
            print("Thanks for playing!")
            break

        # Gravity shift: tilting uses up your turn
        if choice in ('l', 'r') and can_tilt:
            if tilts_left[current_player] == 0:
                print("You already used your tilt this game.")
                continue
            tilts_left[current_player] -= 1
            game.tilt('left' if choice == 'l' else 'right')
            print(f"{current_player.capitalize()} tilted the board!")

            # A tilt can make four in a row for either player (or both)
            red_wins = game.check_win('red')
            yellow_wins = game.check_win('yellow')
            if red_wins or yellow_wins:
                print()
                game.print_board()
                if red_wins and yellow_wins:
                    print("Both players connected four. It's a draw!")
                elif red_wins:
                    print("Red wins!")
                else:
                    print("Yellow wins!")
                break

        else:
            # Make sure they typed a number from 1 to 7
            if not choice.isdigit() or not 1 <= int(choice) <= game.cols:
                tilt_hint = ", or L / R to tilt" if can_tilt else ""
                print(f"Please type a number from 1 to {game.cols}{tilt_hint}.")
                continue
            col = int(choice)

            # Make sure that column has room
            if not game.is_valid_move(col):
                print("That column is full. Pick another one.")
                continue

            game.drop_piece(col, current_player)

            if game.check_win(current_player):
                print()
                game.print_board()
                print(f"{current_player.capitalize()} wins!")
                break

        # If the top row has no empty spots, the board is full
        if 0 not in game.board[0]:
            print()
            game.print_board()
            print("The board is full. It's a draw!")
            break

        # Switch turns
        if current_player == 'red':
            current_player = 'yellow'
        else:
            current_player = 'red'


# This only runs when you run main.py directly (python main.py, or the Run button in PyCharm).
if __name__ == "__main__":
    play_terminal_game()
