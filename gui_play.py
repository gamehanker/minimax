import tkinter as tk
from tkinter import messagebox

from board import BoardConfig, GomokuBoard
from agents import MinimaxAlphaBetaAgent, HumanAgent  # HumanAgent unused but imported for clarity
from eval import evaluate_v2

CELL_SIZE = 80
PADDING = 20
STONE_RADIUS = 26

class GomokuGUI:
    def __init__(self, master: tk.Tk):
        self.master = master
        self.master.title("6x6 Gomoku (Human vs AI)")

        self.cfg = BoardConfig(9, 9, 5)
        self.board = GomokuBoard(self.cfg)
        self.ai = MinimaxAlphaBetaAgent(depth=3, eval_fn=evaluate_v2)
        self.human_player = 1  # 1 or -1

        w = self.cfg.width * CELL_SIZE + 2 * PADDING
        h = self.cfg.height * CELL_SIZE + 2 * PADDING
        self.canvas = tk.Canvas(master, width=w, height=h, bg="#f5f5dc")
        self.canvas.pack(side=tk.TOP)

        control = tk.Frame(master)
        control.pack(fill=tk.X, pady=4)

        tk.Button(control, text="Human First", command=lambda: self.reset_game(human_first=True)).pack(side=tk.LEFT, padx=4)
        tk.Button(control, text="AI First", command=lambda: self.reset_game(human_first=False)).pack(side=tk.LEFT, padx=4)
        tk.Button(control, text="Reset", command=lambda: self.reset_game(human_first=self.human_player == 1)).pack(side=tk.LEFT, padx=4)
        tk.Label(control, text="Click a cell to place your stone.").pack(side=tk.LEFT, padx=8)

        self.status_var = tk.StringVar()
        self.status_var.set("Human plays X. Click to start.")
        self.status = tk.Label(master, textvariable=self.status_var, anchor="w")
        self.status.pack(fill=tk.X, padx=4, pady=4)

        self.canvas.bind("<Button-1>", self.on_click)
        self.draw_board()

    def reset_game(self, human_first: bool):
        self.board = GomokuBoard(self.cfg)
        self.ai.last_stats.nodes = 0
        self.ai.last_stats.time_ms = 0.0
        self.human_player = 1 if human_first else -1
        self.draw_board()
        if human_first:
            self.status_var.set("Your turn (X).")
        else:
            self.status_var.set("AI thinking...")
            self.master.after(50, self.ai_move)

    def on_click(self, event):
        if self.board.check_winner() != 0:
            return
        if self.board.current_player != self.human_player:
            return

        x = (event.x - PADDING) // CELL_SIZE
        y = (event.y - PADDING) // CELL_SIZE
        if not self.board.in_bounds(x, y):
            return
        if (x, y) not in self.board.get_legal_moves():
            return

        self.board.do_move((x, y))
        self.draw_board()
        winner = self.board.check_winner()
        if winner:
            self.end_game(winner)
            return
        self.status_var.set("AI thinking...")
        self.master.after(50, self.ai_move)

    def ai_move(self):
        if self.board.check_winner() != 0:
            return
        if self.board.current_player == self.human_player:
            return
        mv = self.ai.choose_move(self.board)
        self.board.do_move(mv)
        self.draw_board()
        winner = self.board.check_winner()
        if winner:
            self.end_game(winner)
            return
        self.status_var.set("Your turn.")

    def draw_board(self):
        self.canvas.delete("all")
        for i in range(self.cfg.width + 1):
            x = PADDING + i * CELL_SIZE
            self.canvas.create_line(x, PADDING, x, PADDING + self.cfg.height * CELL_SIZE)
        for j in range(self.cfg.height + 1):
            y = PADDING + j * CELL_SIZE
            self.canvas.create_line(PADDING, y, PADDING + self.cfg.width * CELL_SIZE, y)

        for y in range(self.cfg.height):
            for x in range(self.cfg.width):
                v = self.board.grid[y][x]
                if v == 0:
                    continue
                cx = PADDING + x * CELL_SIZE + CELL_SIZE // 2
                cy = PADDING + y * CELL_SIZE + CELL_SIZE // 2
                color = "black" if v == 1 else "red"
                self.canvas.create_oval(
                    cx - STONE_RADIUS,
                    cy - STONE_RADIUS,
                    cx + STONE_RADIUS,
                    cy + STONE_RADIUS,
                    fill=color,
                    outline="white",
                    width=2,
                )

    def end_game(self, winner: int):
        if winner == 2:
            msg = "Draw"
        elif winner == self.human_player:
            msg = "You win!"
        else:
            msg = "AI wins."
        self.status_var.set(msg + f" | AI nodes: {self.ai.last_stats.nodes}, time_ms: {self.ai.last_stats.time_ms:.1f}")
        messagebox.showinfo("Game Over", msg)


def main():
    root = tk.Tk()
    app = GomokuGUI(root)
    app.reset_game(human_first=True)
    root.mainloop()

if __name__ == "__main__":
    main()
