# Chess Blunder Tracker

A Python command-line tool that checks my chess games with Stockfish and shows me where I blunder most.

## The Problem
I play competitive chess. After every loss I know I blundered but I don't know if it's the same mistake every time. Engines show one error at a time, and reviewing by hand takes forever. You can't train a weakness you can't name, so this tool names it.

## How It Works
1. I pick my color and type my moves one at a time. Illegal moves get rejected.
2. After each move, Stockfish scores the position from my side.
3. If my score drops by more than 150 centipawns in one move, it's a blunder. It gets labeled opening (moves 1-15), middlegame (16-35), or endgame (36+).
4. When I type `done`, the game's blunders get saved to `games.json`.
5. Once I have 10 saved games, the report counts blunders per phase and names my worst one. I can filter it by white, black, or all games.

![System diagram](System_Diagram.png)

## Tech Stack
- **Language:** Python 3.8 or newer
- **Library:** python-chess 
- **External tool:** Stockfish (chess engine, runs on my machine)
- **Storage:** a plain JSON file, `games.json`, made automatically on the first run

## Setup
Run these from a fresh terminal. It takes about 5 minutes.

1. Clone the repo:
   ```
   git clone https://github.com/Aahan64/chess_blunder_tracker.git
   cd chess_blunder_tracker
   ```
2. Make a virtual environment:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install the library:
   ```
   pip install -r requirements.txt
   ```
4. Install Stockfish:
   - Mac: `brew install stockfish`
   - Linux: `sudo apt install stockfish`
5. Run it from the repo folder:
   ```
   python src/main.py
   ```

## Example
Pieces need capital letters (Q, N, B, R, K). Castle with `O-O`. Type `done` to end a game.

```
Are you White or Black? (w/b): w
Enter moves like e4 or Nf3. Use capitals for pieces. Type 'done' to finish.
White move: e4
Black move: e5
White move: Qf3
Black move: Nc6
White move: Qxf7
Blunder! Eval dropped 888 cp (opening)
Black move: done
Blunders this game: 1
Move 3: Qxf7+ (opening)
Game saved. Total games: 1
Report for white, black, or all games? all
Need 9 more all games for a report.
```

With 10 or more saved games, the report looks like this:
```
opening: 4
middlegame: 7
endgame: 2
Your worst phase is the middlegame.
```

## What Changed From My Plan
- Photo input is gone. Reading a board from a picture was a whole project by itself.
- The blunder line went from 200 to 150 centipawns. 200 missed too much.
- The phase cutoffs moved from 1-10 / 11-30 / 31+ to 1-15 / 16-35 / 36+. It matched my games better.
- My Schedule feature became the color filter. Blunder types were more than I could finish and explain well.

## Roadmap
- [x] Set up the repo, python-chess, and Stockfish
- [x] Move entry loop that rejects illegal moves
- [x] Stockfish eval after every move
- [x] Flag blunders (eval drop over 150 cp)
- [x] Label blunders by game phase
- [x] Save and load games with `games.json`
- [x] Report blunders per phase after 10 games
- [x] Schedule feature: filter the report by white, black, or all games
- [ ] Tag blunder types (hung piece, missed tactic, other)
- [ ] Import games from PGN files
- [ ] Charts of blunder trends over time

## Demo
Video walkthrough: https://youtu.be/87s6wP6Qlw4

## Docs
- [Eisenhower Matrix](Eisenhower_Matrix.pdf)
- [System Diagram](System_Diagram.png)