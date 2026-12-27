# The Flask microservice: receives a board, replies with the computer's move.
import random

import joblib
import pandas as pd
from flask import Flask, jsonify, request

from train import COLS, move, winner

MISTAKE_RATE = 0  # 0 = never play a random move, 1 = completely random

model = joblib.load("tictactoe_tree.joblib")
app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/move")
def best_move():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object."), 400

    board, mark = data.get("board"), data.get("mark")
    if (not isinstance(board, list) or len(board) != 9
            or any(s not in ("", "x", "o") for s in board)
            or mark not in ("x", "o")):
        return jsonify(error="Need a 9-square board and mark 'x' or 'o'."), 400

    # The model always sees the computer as -1, whichever letter it plays
    b = tuple(0 if s == "" else -1 if s == mark else 1 for s in board)
    free = [i for i in range(9) if b[i] == 0]
    if not free or winner(b):
        return jsonify(error="The game is already over."), 400

    # Sometimes play a random square, so that you have a chance to win
    if random.random() < MISTAKE_RATE:
        return jsonify(position=random.choice(free))

    for i in free:  # win at once if possible
        if winner(move(b, i, -1)) == -1:
            return jsonify(position=i)

    options = pd.DataFrame([move(b, i, -1) for i in free], columns=COLS)
    rank = {"won": 2, "draw": 1, "lost": 0}
    best = max(zip(free, model.predict(options)), key=lambda t: rank[t[1]])
    return jsonify(position=best[0])


if __name__ == "__main__":
    app.run(port=8000)
