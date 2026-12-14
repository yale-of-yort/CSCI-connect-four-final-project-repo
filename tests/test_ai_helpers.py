import copy
import os
import sys

# Let the tests import ai.py and connect_four.py from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from ai import drop, is_terminal, undo, valid_moves
from connect_four import ConnectFourBoard

RED, YELLOW = 3, 2


def new_game():
    return ConnectFourBoard(6, 7)


def board_from_rows(rows):
    """Build a game from 6 strings, top row first: R = red, Y = yellow, . = empty."""
    game = new_game()
    codes = {'R': RED, 'Y': YELLOW, '.': 0}
    game.board = [[codes[ch] for ch in row] for row in rows]
    return game


# ---------- valid_moves ----------

def test_empty_board_has_all_columns():
    assert valid_moves(new_game()) == [0, 1, 2, 3, 4, 5, 6]


def test_full_column_is_not_valid():
    game = new_game()
    for i in range(6):
        drop(game, 3, 'red' if i % 2 == 0 else 'yellow')
    assert 3 not in valid_moves(game)
    assert len(valid_moves(game)) == 6


# ---------- drop / undo ----------

def test_drop_lands_on_bottom_then_stacks():
    game = new_game()
    assert drop(game, 0, 'red') == 5
    assert drop(game, 0, 'yellow') == 4
    assert game.board[5][0] == RED
    assert game.board[4][0] == YELLOW


def test_drop_on_full_column_raises():
    game = new_game()
    for _ in range(6):
        drop(game, 2, 'red')
    with pytest.raises(ValueError):
        drop(game, 2, 'yellow')


def test_drop_then_undo_restores_board():
    game = new_game()
    drop(game, 1, 'red')
    drop(game, 4, 'yellow')
    before = copy.deepcopy(game.board)
    row = drop(game, 4, 'red')
    undo(game, row, 4)
    assert game.board == before


# ---------- is_terminal ----------

def test_empty_board_is_not_terminal():
    assert not is_terminal(new_game())


def test_mid_game_board_is_not_terminal():
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        "...Y...",
        "..RY...",
        "..RYR..",
    ])
    assert not is_terminal(game)


def test_horizontal_win_is_terminal():
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        ".RRRR..",
    ])
    assert is_terminal(game)


def test_vertical_win_is_terminal():
    game = board_from_rows([
        ".......",
        ".......",
        "......Y",
        "......Y",
        "......Y",
        "......Y",
    ])
    assert is_terminal(game)


def test_down_right_diagonal_win_is_terminal():
    game = board_from_rows([
        ".......",
        ".......",
        "R......",
        "YR.....",
        "YYR....",
        "YYYR...",
    ])
    assert is_terminal(game)


def test_down_left_diagonal_win_is_terminal():
    game = board_from_rows([
        ".......",
        ".......",
        "......Y",
        ".....YR",
        "....YRR",
        "...YRRR",
    ])
    assert is_terminal(game)


def test_full_board_with_no_winner_is_terminal():
    # Alternating rows in pairs: no line of 4 in any direction.
    game = board_from_rows([
        "RYRYRYR",
        "RYRYRYR",
        "YRYRYRY",
        "YRYRYRY",
        "RYRYRYR",
        "RYRYRYR",
    ])
    assert not game.check_win('red') and not game.check_win('yellow')
    assert is_terminal(game)
