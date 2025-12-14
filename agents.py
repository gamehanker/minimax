# agents.py
import math
import random
import time
from dataclasses import dataclass
from typing import Callable, Optional, Tuple, List

from board import GomokuBoard, Move

EvalFn = Callable[[GomokuBoard, int], float]

@dataclass
class SearchStats:
    nodes: int = 0
    time_ms: float = 0.0
    prunes: int = 0
    branching_sum: int = 0
    branching_count: int = 0

class RandomAgent:
    def choose_move(self, board: GomokuBoard) -> Move:
        return random.choice(board.get_legal_moves())


class HumanAgent:
    """Command-line human agent for quick man-vs-AI games."""

    def choose_move(self, board: GomokuBoard) -> Move:
        legal = set(board.get_legal_moves())
        while True:
            try:
                raw = input("Your move (x y): ").strip().replace(",", " ")
                parts = [p for p in raw.split(" ") if p]
                if len(parts) != 2:
                    print("Please enter two integers: x y")
                    continue
                x, y = int(parts[0]), int(parts[1])
                mv = (x, y)
                if mv not in legal:
                    print("Illegal move. Legal moves:", sorted(legal))
                    continue
                return mv
            except ValueError:
                print("Invalid input. Example: 2 3")

class MinimaxAlphaBetaAgent:
    def __init__(self, depth: int, eval_fn: EvalFn, neighbor_radius: int = 1):
        self.depth = depth
        self.eval_fn = eval_fn
        self.neighbor_radius = neighbor_radius
        self.last_stats = SearchStats()

    @staticmethod
    def gen_candidate_moves(board: GomokuBoard, radius: int = 1) -> List[Move]:
        """Generate moves near existing stones to cut branching."""
        w, h = board.w, board.h
        stones = [(x, y) for y in range(h) for x in range(w) if board.grid[y][x] != 0]
        if not stones:
            cx, cy = w // 2, h // 2
            return [(cx, cy)]

        cand = set()
        for sx, sy in stones:
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    x, y = sx + dx, sy + dy
                    if 0 <= x < w and 0 <= y < h and board.grid[y][x] == 0:
                        cand.add((x, y))
        if not cand:
            return board.get_legal_moves()
        return list(cand)

    def order_moves(self, board: GomokuBoard, moves: List[Move], player: int) -> List[Move]:
        """Move ordering using heuristic; better-for-player first."""
        scored = []
        for x, y in moves:
            board.grid[y][x] = player
            s = self.eval_fn(board, player)
            board.grid[y][x] = 0
            scored.append((s, (x, y)))
        scored.sort(key=lambda t: t[0], reverse=True)
        return [m for _, m in scored]

    def choose_move(self, board: GomokuBoard) -> Move:
        start = time.perf_counter()
        self.last_stats = SearchStats(nodes=0, time_ms=0.0, prunes=0, branching_sum=0, branching_count=0)

        player = board.current_player  # maximize for current player
        best_move: Optional[Move] = None
        best_val = -math.inf

        moves = self.gen_candidate_moves(board, radius=self.neighbor_radius)
        # 小加速：隨機打散避免每盤都一樣（也能讓實驗比較公平），再做 ordering。
        random.shuffle(moves)
        moves = self.order_moves(board, moves, player)

        alpha, beta = -math.inf, math.inf
        for mv in moves:
            board.do_move(mv)
            val = self._minimax(board, self.depth - 1, alpha, beta, maximizing=False, root_player=player)
            board.undo_move()
            if val > best_val:
                best_val = val
                best_move = mv
            alpha = max(alpha, best_val)
            if alpha >= beta:
                break

        end = time.perf_counter()
        self.last_stats.time_ms = (end - start) * 1000.0

        # fallback
        return best_move if best_move is not None else random.choice(board.get_legal_moves())

    def _minimax(self, board: GomokuBoard, depth: int, alpha: float, beta: float,
                maximizing: bool, root_player: int) -> float:
        self.last_stats.nodes += 1

        winner = board.check_winner()
        if depth == 0 or winner != 0:
            return self.eval_fn(board, root_player)

        moves = self.gen_candidate_moves(board, radius=self.neighbor_radius)
        if not moves:
            moves = board.get_legal_moves()
        current_player = board.current_player
        moves = self.order_moves(board, moves, current_player)

        self.last_stats.branching_sum += len(moves)
        self.last_stats.branching_count += 1
        if maximizing:
            value = -math.inf
            for mv in moves:
                board.do_move(mv)
                value = max(value, self._minimax(board, depth - 1, alpha, beta, False, root_player))
                board.undo_move()
                alpha = max(alpha, value)
                if alpha >= beta:
                    self.last_stats.prunes += 1
                    break
            return value
        else:
            value = math.inf
            for mv in moves:
                board.do_move(mv)
                value = min(value, self._minimax(board, depth - 1, alpha, beta, True, root_player))
                board.undo_move()
                beta = min(beta, value)
                if beta <= alpha:
                    self.last_stats.prunes += 1
                    break
            return value
