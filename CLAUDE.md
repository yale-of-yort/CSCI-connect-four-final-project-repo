# Connect 4 — AI opponent

- Python 3. Web game: `python -m http.server 8000`, then open http://localhost:8000 (ui.py runs in the browser via PyScript).
  Terminal game: `python main.py`. Tests: `.venv\Scripts\python -m pytest -q`
- Board: `ConnectFourBoard.board` in connect_four.py is a 6x7 list of lists. Row 0 is the TOP, row 5 the bottom.
  0 = empty, 3 = red, 2 = yellow. `drop_piece(col, piece)` and `is_valid_move(col)` take 1-based columns (1-7)
  and color strings ('red' / 'yellow'). The AI helpers in ai.py use 0-based columns.
- I am learning this code for interviews: explain every new function in 2-3 sentences
  and add a short comment on the "why," not the "what."
- Keep AI logic in ai.py, separate from the game loop.
- Never change game rules or the existing UI without asking.
- I write `score_position` myself. Review it when asked; don't rewrite it.
