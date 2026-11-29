import json
import shutil
import sys

import chess
import chess.engine

THINK_TIME = 0.1    # seconds per position, short enough that typing moves never feels slow
BLUNDER_DROP = 150  # about a pawn and a half, crucial enough
MIN_GAMES = 10      # fewer games than this and the pattern means very little
SAVE_FILE = "games.json"


def start_engine():
    path = shutil.which("stockfish")
    if path is None:
        print("Stockfish not found. Install it with: brew install stockfish")
        sys.exit(1)
    return chess.engine.SimpleEngine.popen_uci(path)


def get_eval(engine, board, my_color):
    info = engine.analyse(board, chess.engine.Limit(time=THINK_TIME))
    # Score from my side, so a lower number always means I got worse
    return info["score"].pov(my_color).score(mate_score=10000)


def get_phase(move_number):
    if move_number <= 15:
        return "opening"
    if move_number <= 35:
        return "middlegame"
    return "endgame"


def load_games():
    try:
        with open(SAVE_FILE) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_games(games):
    with open(SAVE_FILE, "w") as f:
        json.dump(games, f, indent=2)


def ask_report_color():
    while True:
        answer = input("Report for white, black, or all games? ").strip().lower()
        if answer in ("white", "black", "all"):
            return answer
        print("Type white, black, or all.")


def print_report(games, report_color):
    # Only keep the games where I played the color I asked for
    if report_color != "all":
        games = [game for game in games if game.get("color") == report_color]

    if len(games) < MIN_GAMES:
        print(f"Need {MIN_GAMES - len(games)} more {report_color} games for a report.")
        return

    counts = {"opening": 0, "middlegame": 0, "endgame": 0}
    for game in games:
        for blunder in game["blunders"]:
            counts[blunder["phase"]] += 1

    for phase, count in counts.items():
        print(f"{phase}: {count}")

    worst = "opening"
    for phase in counts:
        if counts[phase] > counts[worst]:
            worst = phase
    print(f"Your worst phase is the {worst}.")


def ask_color():
    while True:
        answer = input("Are you White or Black? (w/b): ").strip().lower()
        if answer == "w":
            return chess.WHITE
        if answer == "b":
            return chess.BLACK
        print("Type w or b.")


def play_game(engine):
    my_color = ask_color()
    board = chess.Board()
    blunders = []
    print("Enter moves like e4 or Nf3. Use capitals for pieces. Type 'done' to finish.")

    last_eval = get_eval(engine, board, my_color)

    while True:
        side = "White" if board.turn == chess.WHITE else "Black"
        text = input(f"{side} move: ").strip()

        if text.lower() == "done":
            break

        try:
            move = board.parse_san(text)
        except ValueError:
            print("Illegal or unreadable move, try again.")
            continue

        # Important to grab these before pushing, because the board changes after
        is_my_move = board.turn == my_color
        move_number = board.fullmove_number
        move_text = board.san(move)
        board.push(move)

        new_eval = get_eval(engine, board, my_color)

        # Only my moves count, I'm tracking my own mistakes
        if is_my_move and last_eval - new_eval > BLUNDER_DROP:
            phase = get_phase(move_number)
            print(f"Blunder! Eval dropped {last_eval - new_eval} cp ({phase})")
            blunders.append({"move_number": move_number, "move": move_text, "phase": phase})

        last_eval = new_eval

    return my_color, blunders


if __name__ == "__main__":
    engine = start_engine()
    games = load_games()
    try:
        my_color, found = play_game(engine)
        print(f"Blunders this game: {len(found)}")
        for blunder in found:
            print(f"Move {blunder['move_number']}: {blunder['move']} ({blunder['phase']})")

        # Saving my color so the report can split white games from black games
        color_name = "white" if my_color == chess.WHITE else "black"
        games.append({"color": color_name, "blunders": found})
        save_games(games)
        print(f"Game saved. Total games: {len(games)}")
        print_report(games, ask_report_color())
    finally:
        engine.quit()