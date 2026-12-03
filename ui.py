"""Web UI for Connect Four Tilt.

This file only handles the screen: drawing the board, clicks, and animations.
All the game RULES live in connect_four.py (the ConnectFourBoard class).
The UI talks to that class through:
    game.board                  - the 2D list (0 = empty, 3 = red, 2 = yellow)
    game.drop_piece(col, piece) - col is 1-7, piece is 'red' or 'yellow'
    game.check_win(piece)       - True if that piece has four in a row
    game.tilt(direction)        - direction is 'left' or 'right' (you write this one!)
"""
import asyncio
import traceback

import js
from pyodide.ffi import create_proxy

document = js.document

ROWS, COLS = 6, 7
COLOR_OF_CODE = {3: "red", 2: "yellow"}
NAME = {"red": "Red", "yellow": "Yellow"}

status_el = document.getElementById("status")
board_el = document.getElementById("board")
preview_el = document.getElementById("preview")
wrap_el = document.getElementById("board-wrap")
tilts_el = document.getElementById("tilts")
error_el = document.getElementById("error")
tilt_left_btn = document.getElementById("tilt-left")
tilt_right_btn = document.getElementById("tilt-right")
new_game_btn = document.getElementById("new-game")

cells = []      # cells[row][col] -> the <div> for that hole
slots = []      # slots[col] -> the hover-preview spot above each column
_proxies = []   # keeps Python event handlers alive while JavaScript uses them
state = {}


# ---------- errors ----------

def show_error(where, exc):
    """Show errors from connect_four.py on the page so they're easy to debug."""
    line = traceback.format_exception_only(type(exc), exc)[-1].strip()
    error_el.textContent = f"Error in {where}: {line}\n(Run connect_four.py in PyCharm with a test board to track it down.)"
    error_el.hidden = False
    js.console.error(traceback.format_exc())


def clear_error():
    error_el.hidden = True


try:
    from connect_four import ConnectFourBoard
except Exception as exc:  # noqa: BLE001 - we want to show any import problem
    ConnectFourBoard = None
    show_error("connect_four.py (while loading it)", exc)


# ---------- drawing ----------

def on(element, event_name, handler):
    proxy = create_proxy(handler)
    _proxies.append(proxy)
    element.addEventListener(event_name, proxy)


def build_board():
    for r in range(ROWS):
        row = []
        for c in range(COLS):
            cell = document.createElement("div")
            cell.className = "cell"
            board_el.appendChild(cell)
            on(cell, "click", lambda evt, c=c: start(play(c)))
            on(cell, "mouseenter", lambda evt, c=c: show_ghost(c))
            row.append(cell)
        cells.append(row)
    for c in range(COLS):
        slot = document.createElement("div")
        slot.className = "slot"
        preview_el.appendChild(slot)
        on(slot, "click", lambda evt, c=c: start(play(c)))
        on(slot, "mouseenter", lambda evt, c=c: show_ghost(c))
        slots.append(slot)
    on(wrap_el, "mouseleave", lambda evt: show_ghost(None))


def make_disc(color):
    disc = document.createElement("div")
    disc.className = f"disc {color}"
    return disc


def render(new_disc=None, settle=False, winning=()):
    board = state["game"].board
    for r in range(ROWS):
        for c in range(COLS):
            cell = cells[r][c]
            cell.innerHTML = ""
            color = COLOR_OF_CODE.get(board[r][c])
            if not color:
                continue
            disc = make_disc(color)
            if (r, c) == new_disc:
                disc.classList.add("drop")
                disc.style.setProperty("--fall", str(r))
            elif settle:
                disc.classList.add("settle")
            if (r, c) in winning:
                disc.classList.add("win")
            cell.appendChild(disc)


def show_ghost(col):
    for slot in slots:
        slot.innerHTML = ""
    if col is None or state.get("over") or state.get("busy"):
        return
    ghost = make_disc(state["turn"])
    ghost.classList.add("ghost")
    slots[col].appendChild(ghost)


def update_status(message=None, color=None):
    color = color or state["turn"]
    text = message or f"{NAME[color]}'s turn"
    status_el.innerHTML = f'<span class="dot {color}"></span><span></span>'
    status_el.lastChild.textContent = text

    can_tilt = (
        not state["over"]
        and not state["busy"]
        and state["tilts"][state["turn"]] > 0
        and hasattr(state["game"], "tilt")
    )
    tilt_left_btn.disabled = not can_tilt
    tilt_right_btn.disabled = not can_tilt
    new_game_btn.disabled = False

    if not hasattr(state["game"], "tilt"):
        tilts_el.textContent = "Tilt is off until you add a tilt(direction) method to ConnectFourBoard."
    else:
        t = state["tilts"]
        tilts_el.textContent = f"Tilts left: Red {t['red']} · Yellow {t['yellow']}"


def find_winning_cells(code):
    """UI-only helper: finds which cells made the four-in-a-row so they can glow."""
    board = state["game"].board
    found = set()
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                line = [(r + i * dr, c + i * dc) for i in range(4)]
                if all(0 <= rr < ROWS and 0 <= cc < COLS and board[rr][cc] == code for rr, cc in line):
                    found.update(line)
    return found


# ---------- game flow ----------

def start(coroutine):
    asyncio.ensure_future(coroutine)


def new_game(evt=None):
    clear_error()
    state.update(
        game=ConnectFourBoard(ROWS, COLS),
        turn="red",
        over=False,
        busy=False,
        tilts={"red": 1, "yellow": 1},
    )
    wrap_el.classList.remove("tilt-left", "tilt-right")
    render()
    show_ghost(None)
    update_status()


def end_game(message, color=None, winners=()):
    state["over"] = True
    winning = set()
    for w in winners:
        winning |= find_winning_cells(3 if w == "red" else 2)
    render(winning=winning)
    show_ghost(None)
    update_status(message, color or state["turn"])


def finish_turn(players_to_check):
    game = state["game"]
    try:
        winners = [p for p in players_to_check if game.check_win(p)]
    except Exception as exc:  # noqa: BLE001
        show_error("check_win()", exc)
        winners = []

    if len(winners) == 2:
        end_game("Both connected four. It's a draw!", state["turn"], winners)
    elif winners:
        end_game(f"{NAME[winners[0]]} wins!", winners[0], winners)
    elif all(spot != 0 for spot in game.board[0]):
        end_game("The board is full. It's a draw!")
    else:
        state["turn"] = "yellow" if state["turn"] == "red" else "red"
        update_status()


async def play(col):
    if not state or state["over"] or state["busy"]:
        return
    game = state["game"]
    if game.board[0][col] != 0:
        update_status(f"Column {col + 1} is full. Pick another.")
        return

    before = [row[col] for row in game.board]
    try:
        game.drop_piece(col + 1, state["turn"])
    except Exception as exc:  # noqa: BLE001
        show_error("drop_piece()", exc)
        return

    landed = next((r for r in range(ROWS) if before[r] == 0 and game.board[r][col] != 0), None)
    state["busy"] = True
    show_ghost(None)
    update_status()
    render(new_disc=(landed, col) if landed is not None else None)
    await asyncio.sleep(0.5)
    state["busy"] = False
    finish_turn([state["turn"]])


async def tilt(direction):
    if not state or state["over"] or state["busy"]:
        return
    game = state["game"]
    player = state["turn"]
    if state["tilts"][player] <= 0 or not hasattr(game, "tilt"):
        return

    state["busy"] = True
    show_ghost(None)
    update_status()
    wrap_el.classList.add(f"tilt-{direction}")
    await asyncio.sleep(0.4)

    try:
        game.tilt(direction)
    except Exception as exc:  # noqa: BLE001
        show_error("tilt()", exc)
        wrap_el.classList.remove(f"tilt-{direction}")
        state["busy"] = False
        update_status()
        return

    state["tilts"][player] -= 1
    wrap_el.classList.remove(f"tilt-{direction}")
    render(settle=True)
    await asyncio.sleep(0.5)
    state["busy"] = False
    finish_turn(["red", "yellow"])  # a tilt can make a line for either player


# ---------- start up ----------

if ConnectFourBoard is not None:
    build_board()
    on(new_game_btn, "click", new_game)
    on(tilt_left_btn, "click", lambda evt: start(tilt("left")))
    on(tilt_right_btn, "click", lambda evt: start(tilt("right")))
    new_game()
else:
    status_el.textContent = "Couldn't load the game. See the error below."
