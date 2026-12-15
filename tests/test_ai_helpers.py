import copy
import os
import sys
import time

# Let the tests import ai.py and connect_four.py from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from ai import (
    CENTER_SCORE, WIN_SCORE, WIN_VALUE, drop, is_terminal, minimax, other,
    pick_best_move, score_position, undo, valid_moves,
)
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

# ---------- score_position ----------
# Each test checks an exact number or a comparison. A bare
# "assert score_position(...)" passes for ANY non-zero result, even a wrong one.

def test_score_position_function():
    # Worked out by hand (columns counted 1-7, like the game):
    # columns 1-4 hold "Y Y Y ." -> open three (+5),
    # columns 2-5 hold "Y Y . ." -> open two (+2), and nothing else scores
    # (column 4 is the center, and it's empty). Total: 5 + 2 = 7.
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "YYY....",
    ])
    assert score_position(game, 'yellow') == 7


def test_empty_board_scores_zero():
    # No pieces means no window scores for either side.
    assert score_position(new_game(), 'yellow') == 0


def test_opponent_threat_scores_negative():
    # Same shape as above but red: from yellow's view it's -7, a threat to block.
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "RRR....",
    ])
    assert score_position(game, 'yellow') == -7


def test_three_scores_higher_than_two():
    two = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "YY.....",
    ])
    three = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "YYY....",
    ])
    assert score_position(three, 'yellow') > score_position(two, 'yellow')


def test_blocked_line_scores_zero():
    # Three yellow stacked in column 1 with red on top can never become four.
    game = board_from_rows([
        ".......",
        ".......",
        "R......",
        "Y......",
        "Y......",
        "Y......",
    ])
    assert score_position(game, 'yellow') == 0


def test_four_in_a_row_beats_everything():
    game = board_from_rows([
        ".......",
        ".......",
        "Y......",
        "Y......",
        "Y......",
        "Y......",
    ])
    assert score_position(game, 'yellow') >= WIN_SCORE


def test_center_piece_gets_bonus():
    # One piece alone fills no window, so only the center bonus counts.
    center = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "...Y...",
    ])
    edge = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        ".......",
        "Y......",
    ])
    assert score_position(center, 'yellow') == CENTER_SCORE
    assert score_position(edge, 'yellow') == 0


def test_no_window_wraps_around_the_board():
    # The old left-diagonal check, starting at the left edge (column 1), used
    # col-1, col-2, col-3 = -1, -2, -3, which Python reads as columns 7, 6, 5.
    # These 4 yellow pieces sit on exactly that fake "wrapped" line.
    # (Gravity is ignored here; we only care about the scoring.)
    # On the real board no line holds two of them, so the score must be 0.
    game = board_from_rows([
        ".......",
        ".......",
        "Y......",
        "......Y",
        ".....Y.",
        "....Y..",
    ])
    assert score_position(game, 'yellow') == 0


def test_red_and_yellow_scores_mirror():
    # Same weights for both sides, so one player's gain is the other's loss.
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        "...Y...",
        "..RY...",
        "..RYR..",
    ])
    assert score_position(game, 'red') == -score_position(game, 'yellow')


# ---------- minimax / pick_best_move ----------
# Columns in these tests are 0-based, like ai.py (column 3 is the center).

def test_empty_board_picks_center():
    assert pick_best_move(new_game(), 'yellow') == 3


def test_takes_immediate_win():
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        "RR.....",
        "YYY....",
    ])
    assert pick_best_move(game, 'yellow') == 3


def test_blocks_opponent_immediate_win():
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        "YY.....",
        "RRR....",
    ])
    assert pick_best_move(game, 'yellow') == 3


def test_prefers_winning_over_blocking():
    # Yellow can win in column 3, or block red's vertical three in column 6.
    # Winning ends the game, so it must pick 3.
    game = board_from_rows([
        ".......",
        ".......",
        "......R",
        "......R",
        "......R",
        "YYY....",
    ])
    assert pick_best_move(game, 'yellow') == 3


def test_does_not_set_up_opponent_win():
    # Red needs the cell in column 3, second row from the bottom. If yellow
    # drops in column 3 now, red lands right there on top and wins.
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        ".......",
        "RRR...Y",
        "YRY...Y",
    ])
    assert pick_best_move(game, 'yellow', depth=4) != 3


def test_search_leaves_board_unchanged():
    # Every drop() during the search must be undone, or the real game breaks.
    game = board_from_rows([
        ".......",
        ".......",
        ".......",
        "...Y...",
        "..RY...",
        "..RYR..",
    ])
    before = copy.deepcopy(game.board)
    pick_best_move(game, 'red', depth=5)
    assert game.board == before


def plain_minimax(game, depth, maximizing, piece):
    """Minimax with NO pruning, used only to check that alpha-beta changes nothing."""
    if game.check_win(piece):
        return WIN_VALUE + depth
    if game.check_win(other(piece)):
        return -WIN_VALUE - depth
    if not valid_moves(game):
        return 0
    if depth == 0:
        return score_position(game, piece)
    mover = piece if maximizing else other(piece)
    scores = []
    for col in valid_moves(game):
        row = drop(game, col, mover)
        scores.append(plain_minimax(game, depth - 1, not maximizing, piece))
        undo(game, row, col)
    return max(scores) if maximizing else min(scores)


@pytest.mark.parametrize("rows", [
    [".......", ".......", ".......", "...Y...", "..RY...", "..RYR.."],
    [".......", ".......", ".......", ".......", "RR.....", "YYY...."],
    [".......", ".......", "...R...", "..YY...", "..RRY..", ".YRYR.."],
])
def test_alpha_beta_matches_plain_minimax(rows):
    # Pruning only skips branches that can't change the answer, so the score
    # with a full (-inf, inf) window must equal the no-pruning score.
    for piece in ('red', 'yellow'):
        game = board_from_rows(rows)
        pruned = minimax(game, 4, float('-inf'), float('inf'), True, piece)
        plain = plain_minimax(game, 4, True, piece)
        assert pruned == plain


def test_depth_5_is_fast_enough():
    start = time.perf_counter()
    pick_best_move(new_game(), 'yellow', depth=5)
    assert time.perf_counter() - start < 2
