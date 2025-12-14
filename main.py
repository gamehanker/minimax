# main.py
from board import BoardConfig, GomokuBoard
from agents import RandomAgent, MinimaxAlphaBetaAgent, HumanAgent
from eval import evaluate_v2
from game import play_game

def main():
    cfg = BoardConfig(9, 9, 5)
    board = GomokuBoard(cfg)
    ai = MinimaxAlphaBetaAgent(depth=3, eval_fn=evaluate_v2)
    human = HumanAgent()

    # 選擇先手
    choice = input("Do you want to move first? (y/n, default n): ").strip().lower()
    human_first = choice == "y"

    if human_first:
        p1, p2 = human, ai
    else:
        p1, p2 = ai, human

    w = play_game(board, p1, p2, show=True)
    print("winner:", w)
    if not human_first:
        print("last ai stats:", ai.last_stats)
    else:
        print("last ai stats (as player -1):", ai.last_stats)

if __name__ == "__main__":
    main()
