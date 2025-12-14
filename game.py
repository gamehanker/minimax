# game.py
from typing import Tuple
from board import GomokuBoard

def play_game(board: GomokuBoard, agent_p1, agent_p2, show: bool = False) -> int:
    """
    agent_p1 controls player=1, agent_p2 controls player=-1
    return: 1 / -1 / 2(draw)
    """
    while True:
        if show:
            print("\n" + board.render())
            print("current_player:", board.current_player)

        agent = agent_p1 if board.current_player == 1 else agent_p2
        mv = agent.choose_move(board)
        board.do_move(mv)

        w = board.check_winner()
        if w != 0:
            if show:
                print("\n" + board.render())
                print("winner:", w)
            return w
