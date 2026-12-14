"""AI opponent for Connect Four.

Everything the computer player needs lives here, separate from the game loop
and the web UI. Helpers use 0-based columns (0-6); ConnectFourBoard itself uses
1-based columns, so the +1 conversion happens only inside drop().
"""

PIECES = ('red', 'yellow')


def valid_moves(game):
    """Return the 0-based columns that still have room.

    A column is playable when its top cell (row 0) is empty, because pieces
    stack up from the bottom. Minimax loops over this list to know which
    moves it can try.
    """
    return [col for col in range(game.cols) if game.board[0][col] == 0]


def drop(game, col, piece):
    """Drop `piece` into 0-based column `col` and return the row it landed in.

    Returning the row is what makes undo() possible without copying the
    whole board. Raises ValueError on a full column instead of letting
    drop_piece wrap around to row -1.
    """
    # Guard first: drop_piece on a full column would silently overwrite the bottom row.
    if game.board[0][col] != 0:
        raise ValueError(f"column {col} is full")
    # Find the landing row ourselves so we know exactly which cell to clear later.
    row = game.rows - 1
    while game.board[row][col] != 0:
        row -= 1
    # Reuse the game's own drop so the AI follows the same rules as a human player.
    game.drop_piece(col + 1, piece)
    return row


def undo(game, row, col):
    """Take back a piece placed by drop().

    Minimax tries thousands of moves; undoing one cell is much cheaper than
    copying the 6x7 board for every move it explores.
    """
    game.board[row][col] = 0


def is_terminal(game):
    """Return True when the game is over: someone has four in a row or the board is full.

    Minimax stops searching at a terminal board, because there are no more
    moves to look at.
    """
    if any(game.check_win(piece) for piece in PIECES):
        return True
    return not valid_moves(game)


# ---------- board scoring ----------

# Scoring weights. Only their sizes relative to each other matter:
# a finished four must beat everything else, and an open three must beat an open two.
# Fix #10: a completed four used to be worth +6, barely more than a three (+3).
# Now it is huge, so the AI always prefers a board where it has won.
WIN_SCORE = 1000
THREE_SCORE = 5     # 3 of mine + 1 empty: one move away from winning
TWO_SCORE = 2       # 2 of mine + 2 empty: a line that is getting started
CENTER_SCORE = 3    # per piece in the middle column (fix #9)

PIECE_CODE = {'red': 3, 'yellow': 2}


def get_windows(game):
    """Return every group of 4 cells in a line, as lists of cell values.

    There are 69 on a 6x7 board: 24 horizontal, 21 vertical and 12 on each
    diagonal. Building the list once means the scoring rules below only have
    to be written one time, not once per direction.
    """
    board = game.board
    windows = []
    # Fix #2: loop over row/column NUMBERS with range(), not over the lists themselves.
    # Fix #3: each direction gets its own start range, copied from check_win in
    # connect_four.py, so a window never runs off the edge of the board.
    # Horizontal: a window starting at column c uses c..c+3, so c can only go up to cols-4.
    for row in range(game.rows):
        for col in range(game.cols - 3):
            windows.append([board[row][col + i] for i in range(4)])
    # Vertical: a window starting at row r uses rows r..r+3, so r stops at rows-4.
    for row in range(game.rows - 3):
        for col in range(game.cols):
            windows.append([board[row + i][col] for i in range(4)])
    # Down-right diagonal (\): both row and column grow, so both ranges shrink by 3.
    for row in range(game.rows - 3):
        for col in range(game.cols - 3):
            windows.append([board[row + i][col + i] for i in range(4)])
    # Down-left diagonal (/): the column SHRINKS by up to 3, so the start column
    # must be at least 3. Starting at 0 made col-1 = -1, which Python reads as
    # "the last column": the old code silently scored lines that wrapped around the board.
    for row in range(game.rows - 3):
        for col in range(3, game.cols):
            windows.append([board[row + i][col - i] for i in range(4)])
    return windows


def score_window(window, piece):
    """Score one group of 4 cells from the point of view of `piece` (3 or 2).

    It COUNTS the pieces instead of checking positions in order, so a gapped
    line like X _ X X is scored the same as X X X _: both are one move from a win.
    """
    # Fix #5 and #7: counting looks at all 4 cells, including the first one,
    # which the old checks skipped (they only looked at offsets +1, +2, +3).
    mine = window.count(piece)
    # Fix #6: count real empties (0). "Not mine" also matched the opponent's
    # pieces, so a window blocked by the opponent used to score points.
    empty = window.count(0)

    # If mine + empty == 4, the window holds no opponent pieces. So any window
    # with BOTH colors falls through to 0: nobody can ever win there.
    if mine == 4:
        return WIN_SCORE
    if mine == 3 and empty == 1:
        return THREE_SCORE
    if mine == 2 and empty == 2:
        return TWO_SCORE
    return 0


def score_position(game, piece_color):
    """Return how good the board is for `piece_color` ('red' or 'yellow').

    Positive means good for that player, negative means good for the opponent.
    Minimax calls this on the boards where it stops searching, to compare them.
    """
    # Fix #1: look up the number directly. The old code wrote piece_Color(...),
    # which tries to CALL the string 'yellow' like a function -> TypeError.
    ai_piece = PIECE_CODE[piece_color]
    opponent_piece = PIECE_CODE['yellow' if piece_color == 'red' else 'red']

    # Fix #4: start both totals at 0 and ADD with +=. The old "ai_score = ..."
    # replaced the total on every pass, so only the last cell checked counted.
    ai_score = 0
    opponent_score = 0
    for window in get_windows(game):
        ai_score += score_window(window, ai_piece)
        opponent_score += score_window(window, opponent_piece)

    # Fix #9: center column bonus. More windows pass through column 3 than any
    # other column, so a piece there helps the most possible lines.
    center_col = game.cols // 2
    center = [game.board[row][center_col] for row in range(game.rows)]
    ai_score += center.count(ai_piece) * CENTER_SCORE
    opponent_score += center.count(opponent_piece) * CENTER_SCORE

    # Fix #8: return the DIFFERENCE. The old version returned only the larger
    # side, so "me 20, them 19" scored the same as "me 20, them 0".
    # Subtracting means every opponent threat lowers the score, which is what
    # makes minimax want to block. Same weights for both sides also means
    # score_position(game, 'red') == -score_position(game, 'yellow').
    return ai_score - opponent_score
















