# experiments_deep.py
import csv
from dataclasses import asdict
from typing import Callable, List, Dict

from board import BoardConfig, GomokuBoard
from game import play_game
from agents import RandomAgent, MinimaxAlphaBetaAgent
from eval import evaluate_v1, evaluate_v2

def run_match(agentA, agentB, n_games: int, cfg: BoardConfig, show: bool = False):
    """
    agentA vs agentB, 會輪流先手
    agentA: on odd games as player=1, on even games as player=-1
    returns stats dict
    """
    winA = loseA = draw = 0
    total_nodes = 0
    total_time_ms = 0.0
    total_moves = 0
    total_prunes = 0
    total_branch_sum = 0
    total_branch_count = 0

    for i in range(n_games):
        board = GomokuBoard(cfg)
        if i % 2 == 0:
            # A is player 1
            w = play_game(board, agentA, agentB, show=show)
            if w == 1: winA += 1
            elif w == -1: loseA += 1
            else: draw += 1
        else:
            # A is player -1
            w = play_game(board, agentB, agentA, show=show)
            if w == -1: winA += 1
            elif w == 1: loseA += 1
            else: draw += 1

        total_moves += len(board.move_stack)

        # 如果 agentA 有 last_stats，就抓一下（只抓 agentA 的 stats）
        if hasattr(agentA, "last_stats"):
            total_nodes += agentA.last_stats.nodes
            total_time_ms += agentA.last_stats.time_ms
            total_prunes += getattr(agentA.last_stats, "prunes", 0)
            total_branch_sum += getattr(agentA.last_stats, "branching_sum", 0)
            total_branch_count += getattr(agentA.last_stats, "branching_count", 0)

    denom = max(1, n_games)
    avg_nodes = total_nodes / denom
    avg_time_ms = total_time_ms / denom
    avg_moves = total_moves / denom
    avg_prunes = total_prunes / denom
    prune_ratio = (total_prunes / total_nodes) if total_nodes > 0 else 0.0
    avg_branching = (total_branch_sum / total_branch_count) if total_branch_count > 0 else 0.0

    return {
        "n_games": n_games,
        "win": winA,
        "lose": loseA,
        "draw": draw,
        "winrate": winA / n_games,
        "avg_nodes": avg_nodes,
        "avg_time_ms": avg_time_ms,
        "avg_moves": avg_moves,
        "avg_prunes": avg_prunes,
        "prune_ratio": prune_ratio,
        "avg_branching": avg_branching,
    }

def main():
    cfg = BoardConfig(width=9, height=9, n_in_row=5)
    n_games = 10

    experiments = []
    # 實驗1：depth vs random (heuristic v2) - 擴展到 depth 3, 4
    for depth in [1, 2, 3, 4]:
        print(f"Running depth={depth}...")
        agent = MinimaxAlphaBetaAgent(depth=depth, eval_fn=evaluate_v2)
        rnd = RandomAgent()
        stats = run_match(agent, rnd, n_games=n_games, cfg=cfg)
        experiments.append({
            "exp": "depth_vs_random",
            "depth": depth,
            "heuristic": "v2",
            **stats
        })

    # 實驗2：heuristic v1 vs v2 (固定 depth=3)
    for hname, hfn in [("v1", evaluate_v1), ("v2", evaluate_v2)]:
        print(f"Running heuristic={hname} depth=3...")
        agent = MinimaxAlphaBetaAgent(depth=3, eval_fn=hfn)
        rnd = RandomAgent()
        stats = run_match(agent, rnd, n_games=n_games, cfg=cfg)
        experiments.append({
            "exp": "heuristic_vs_random",
            "depth": 3,
            "heuristic": hname,
            **stats
        })

    # 輸出 CSV
    out_path = "results_deep.csv"
    keys = list(experiments[0].keys())
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(experiments)

    print("Saved:", out_path)
    for row in experiments:
        print(row)

if __name__ == "__main__":
    main()
