# eval.py
from typing import Tuple
from board import GomokuBoard

def _windows(board: GomokuBoard):
    """Yield all length-k windows on all 4 directions."""
    w, h, k = board.w, board.h, board.k
    g = board.grid
    dirs = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for y in range(h):
        for x in range(w):
            for dx, dy in dirs:
                endx, endy = x + (k - 1) * dx, y + (k - 1) * dy
                if 0 <= endx < w and 0 <= endy < h:
                    window = []
                    for i in range(k):
                        window.append(g[y + i * dy][x + i * dx])
                    yield window

def evaluate_v1(board: GomokuBoard, player: int) -> float:
    """
    超簡易：只看每個 k-window 裡面我方子數/對方子數。
    """
    winner = board.check_winner()
    if winner == player:
        return 1e6
    if winner == -player:
        return -1e6
    if winner == 2:
        return 0.0

    score = 0.0
    for win in _windows(board):
        pc = win.count(player)
        oc = win.count(-player)
        if pc > 0 and oc > 0:
            continue  # blocked window
        if pc > 0:
            score += (10 ** pc)
        elif oc > 0:
            score -= (10 ** oc)
    return score

def evaluate_v2(board: GomokuBoard, player: int) -> float:
    """
    進階一點：強調「三子一空」與防守（對方三子一空扣更大）。
    """
    winner = board.check_winner()
    if winner == player:
        return 1e6
    if winner == -player:
        return -1e6
    if winner == 2:
        return 0.0

    # 可調權重：你之後做實驗就改這些
    W_1 = 1
    W_2 = 8
    W_3 = 80
    W_3_OPEN = 200   # 三子 + 一空
    W_4 = 100000     # 幾乎等同勝利（但終局已處理）

    DEF_MULT = 1.2   # 防守略重要

    score = 0.0
    for win in _windows(board):
        pc = win.count(player)
        oc = win.count(-player)
        ec = win.count(0)

        if pc > 0 and oc > 0:
            continue

        # 我方
        if pc > 0:
            if pc == 1:
                score += W_1
            elif pc == 2:
                score += W_2
            elif pc == 3 and ec == 1:
                score += W_3_OPEN
            elif pc == 3:
                score += W_3
            elif pc >= 4:
                score += W_4

        # 對方（防守）
        if oc > 0:
            if oc == 1:
                score -= DEF_MULT * W_1
            elif oc == 2:
                score -= DEF_MULT * W_2
            elif oc == 3 and ec == 1:
                score -= DEF_MULT * W_3_OPEN
            elif oc == 3:
                score -= DEF_MULT * W_3
            elif oc >= 4:
                score -= DEF_MULT * W_4

    return score
