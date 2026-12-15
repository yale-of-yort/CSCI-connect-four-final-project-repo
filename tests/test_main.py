import os
import sys

# Let the tests import main.py from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import main


@pytest.fixture
def type_inputs(monkeypatch):
    """Return a function that queues up fake keyboard input.

    The game loop waits on input(), so tests need scripted answers. If the game
    asks for more than we queued, next() raises and the test fails instead of hanging.
    """
    def queue(*answers):
        remaining = iter(answers)
        monkeypatch.setattr("builtins.input", lambda prompt="": next(remaining))
    return queue


def fail_if_called(*args):
    raise AssertionError("the AI should not be used in 2-player mode")


# ---------- choose_ai_player ----------

def test_one_player_gives_ai_yellow(type_inputs):
    type_inputs("1")
    assert main.choose_ai_player() == 'yellow'


def test_two_players_means_no_ai(type_inputs):
    type_inputs("2")
    assert main.choose_ai_player() is None


def test_menu_asks_again_after_bad_input(type_inputs, capsys):
    type_inputs("hello", "", "3", "1")
    assert main.choose_ai_player() == 'yellow'
    assert capsys.readouterr().out.count("Please type 1 or 2.") == 3


# ---------- game loop ----------

def test_ai_moves_without_asking_for_input(type_inputs, monkeypatch, capsys):
    # A fake AI that always returns 0-based column 0 must land in column 1.
    monkeypatch.setattr(main, "pick_best_move", lambda game, piece: 0)
    type_inputs("1", "7", "q")
    main.play_terminal_game()
    out = capsys.readouterr().out
    assert "Yellow (AI) plays column 1" in out
    # Bottom row: yellow (2) on the far left, red (3) on the far right.
    assert "[2, 0, 0, 0, 0, 0, 3]" in out


def test_ai_can_win_the_game(type_inputs, monkeypatch, capsys):
    monkeypatch.setattr(main, "pick_best_move", lambda game, piece: 0)
    type_inputs("1", "7", "6", "7", "6")
    main.play_terminal_game()
    assert "Yellow wins!" in capsys.readouterr().out


def test_real_ai_blocks_a_vertical_three(type_inputs, capsys):
    # Red stacks column 1 three times, so the AI's third move must block it.
    type_inputs("1", "1", "1", "1", "q")
    main.play_terminal_game()
    ai_moves = [line for line in capsys.readouterr().out.splitlines() if "(AI) plays" in line]
    assert ai_moves[2] == "Yellow (AI) plays column 1"


def test_two_player_mode_never_calls_the_ai(type_inputs, monkeypatch, capsys):
    monkeypatch.setattr(main, "pick_best_move", fail_if_called)
    type_inputs("2", "1", "2", "1", "2", "1", "2", "1")
    main.play_terminal_game()
    assert "Red wins!" in capsys.readouterr().out
