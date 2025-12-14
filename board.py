# board.py
from dataclasses import dataclass
from typing import List, Tuple, Optional

Move = Tuple[int, int]  # (x, y)

@dataclass
class BoardConfig:
    width: int = 9
    height: int = 9
    n_in_row: int = 5  # 改為五子棋

class GomokuBoard:
    def __init__(self, cfg: BoardConfig):
        self.cfg = cfg
        self.w, self.h, self.k = cfg.width, cfg.height, cfg.n_in_row
        self.grid = [[0 for _ in range(self.w)] for _ in range(self.h)]
        self.current_player = 1  # 1: black, -1: white
        self.move_stack: List[Move] = []

    def clone(self) -> "GomokuBoard":
        b = GomokuBoard(self.cfg)
        b.grid = [row[:] for row in self.grid]
        b.current_player = self.current_player
        b.move_stack = self.move_stack[:]
        return b

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get_legal_moves(self) -> List[Move]:
        moves = []
        for y in range(self.h):
            for x in range(self.w):
                if self.grid[y][x] == 0:
                    moves.append((x, y))
        return moves

    def do_move(self, move: Move) -> None:
        x, y = move
        if not self.in_bounds(x, y):
            raise ValueError("Move out of bounds")
        if self.grid[y][x] != 0:
            raise ValueError("Cell already occupied")
        self.grid[y][x] = self.current_player
        self.move_stack.append(move)
        self.current_player *= -1

    def undo_move(self) -> None:
        if not self.move_stack:
            return
        self.current_player *= -1
        x, y = self.move_stack.pop()
        self.grid[y][x] = 0

    def is_full(self) -> bool:
        return all(self.grid[y][x] != 0 for y in range(self.h) for x in range(self.w))

    def check_winner(self) -> int:
        """
        return:
          1  : player 1 win
         -1  : player -1 win
          0  : not ended
          2  : draw
        """
        lines = [(1, 0), (0, 1), (1, 1), (1, -1)]
        for y in range(self.h):
            for x in range(self.w):
                p = self.grid[y][x]
                if p == 0:
                    continue
                for dx, dy in lines:
                    cnt = 1
                    nx, ny = x + dx, y + dy
                    while self.in_bounds(nx, ny) and self.grid[ny][nx] == p:
                        cnt += 1
                        if cnt >= self.k:
                            return p
                        nx, ny = nx + dx, ny + dy

        if self.is_full():
            return 2
        return 0

    def render(self) -> str:
        # simple ASCII
        symbols = {1: "X", -1: "O", 0: "."}
        rows = []
        for y in range(self.h):
            rows.append(" ".join(symbols[self.grid[y][x]] for x in range(self.w)))
        return "\n".join(rows)
