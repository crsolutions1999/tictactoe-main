# Builds the 3^9-row table and trains the decision tree.
# X (human) = 1, O (computer) = -1, empty = 0
from functools import lru_cache
from itertools import product

import joblib
import pandas as pd
from sklearn.tree import DecisionTreeClassifier

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6),
         (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
COLS = [f"c{i}" for i in range(1, 10)]


def winner(b):
    for i, j, k in LINES:
        if b[i] != 0 and b[i] == b[j] == b[k]:
            return b[i]
    return 0


def move(b, i, p):
    return b[:i] + (p,) + b[i + 1:]


@lru_cache(maxsize=None)
def minimax(b, p):
    """Result for the computer when p moves next: +1 win, 0 draw, -1 loss."""
    w = winner(b)
    if w or 0 not in b:
        return -w
    s = [minimax(move(b, i, p), -p) for i in range(9) if b[i] == 0]
    return max(s) if p == -1 else min(s)


if __name__ == "__main__":
    boards = list(product([-1, 0, 1], repeat=9))
    names = {1: "won", 0: "draw", -1: "lost"}
    df = pd.DataFrame(boards, columns=COLS)
    # The service only asks about boards just after the computer's move,
    # so every row is labelled with the human to move. This holds no matter
    # who started the game.
    df["result"] = [names[minimax(b, 1)] for b in boards]
    model = DecisionTreeClassifier(random_state=0).fit(df[COLS], df["result"])
    print("Rows, columns:", df.shape, "| training accuracy:",
          model.score(df[COLS], df["result"]))
    joblib.dump(model, "tictactoe_tree.joblib")
