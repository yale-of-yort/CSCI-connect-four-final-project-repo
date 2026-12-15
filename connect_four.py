

class ConnectFourBoard:

  def __init__(self, rows, cols):
   board = []
   self.rows = rows
   self.cols = cols
   self.board = board
   for row in range(rows):
      board.append([])
      for col in range(cols):
         board[row].append(0)


  def print_board(self):
      board = self.board
      for row in board:
        print(row)

  def drop_piece(self, col, piece):
      # TODO (Name): put piece in the lowest empty row of col
      board = self.board
      col_slot = col - 1
      row = len(self.board) - 1
      piece_codename = ''
      if piece == 'red':
          piece_codename = 3
      if piece == 'yellow':
          piece_codename = 2
      while board[row][col_slot] != 0:
             row -= 1
      board[row][col_slot] = piece_codename
      return board


  def is_valid_move(self, col):
      # TODO (Name): return True if col isn't full
      col_slot = col -1
      board = self.board
      for row in range(len(board)):
          if board[row][col_slot] != 0:
              return False
          else:
              return True

  def check_win(self, piece):
 # TODO (Name): return True if piece has 4 in a row
     board = self.board

     if piece == 'red':
      piece_codename = 3
     if piece == 'yellow':
      piece_codename = 2
     # checks horizontal
     for row in range(len(board)):
         for col in range(len(board[row])-3):
            if board[row][col] == piece_codename and board[row][col+1] == piece_codename and board[row][col+2] == piece_codename and board[row][col+3] == piece_codename:
              return True
     # checks vertical
     for row in range(len(board)-3):
         for col in range(len(board[row])):
            if board[row][col] == piece_codename and board[row+1][col] == piece_codename and board[row+2][col] == piece_codename and board[row+3][col] == piece_codename:
              return True
     # checks right diagnol
     for row in range(len(board)-3):
         for col in range(len(board[row])-3):
            if board[row][col] == piece_codename and board[row+1][col+1] == piece_codename and board[row+2][col+2] == piece_codename and board[row+3][col+3] == piece_codename:
              return True
     # checks left diagnal
     for row in range(len(board)-3):
         for col in range(3, len(board[row])):
            if board[row][col] == piece_codename and board[row+1][col-1] == piece_codename and board[row+2][col-2] == piece_codename and board[row+3][col-3] == piece_codename:
              return True


     return False
'''
  def tilt(self, direction):
      # Gravity shift: tilt the board 'left' or 'right'.
      # Step 1 (slide): in every row, all pieces slide to that wall, keeping their order.
      for row in range(self.rows):
          pieces = [spot for spot in self.board[row] if spot != 0]
          empty = [0] * (self.cols - len(pieces))
          if direction == 'left':
              self.board[row] = pieces + empty
          else:
              self.board[row] = empty + pieces

      # Step 2 (settle): gravity pulls down again, so in every column the pieces fall to the bottom.
      for col in range(self.cols):
          pieces = [self.board[row][col] for row in range(self.rows) if self.board[row][col] != 0]
          new_column = [0] * (self.rows - len(pieces)) + pieces
          for row in range(self.rows):
              self.board[row][col] = new_column[row]
'''


'''

def quick_test():
  # Your test boards from before. Call quick_test() to run them.
  tb = ConnectFourBoard(6,7, )

  tb.drop_piece(1, 'yellow')
  tb.drop_piece(2, 'yellow')
  tb.drop_piece(3, 'yellow')
  tb.drop_piece(4, 'yellow')

  tb.print_board()
  print(tb.check_win('yellow'))
'''
'''
def play_terminal_game():
    """Two players take turns in the terminal until someone wins or the board fills up."""
    game = ConnectFourBoard(6, 7)
    current_player = 'red'
    tilts_left = {'red': 1, 'yellow': 1}   # each player can tilt once per game

    print("Connect Four! (3 = red, 2 = yellow, 0 = empty)")
    print("Type a column number from 1 to 7, or q to quit.")
    print("Once per game you can type L or R instead, to tilt the board left or right.")

    while True:
        print()
        game.print_board()
        print(" " + "  ".join(str(c) for c in range(1, game.cols + 1)))
        print(f"Tilts left: red {tilts_left['red']}, yellow {tilts_left['yellow']}")

        choice = input(f"{current_player.capitalize()}, pick a column: ").strip().lower()

        # Let players quit
        if choice == 'q':
            print("Thanks for playing!")
            break

        # Gravity shift: tilting uses up your turn
        if choice in ('l', 'r'):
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
                print(f"Please type a number from 1 to {game.cols}, or L / R to tilt.")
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


# This only runs when you run connect_four.py directly (like the Run button in PyCharm).
# It does NOT run when the web page imports this file, so the web UI keeps working.
 if __name__ == "__main__":
    play_terminal_game()
'''