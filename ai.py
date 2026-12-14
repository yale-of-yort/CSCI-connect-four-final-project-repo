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
