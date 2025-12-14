# 五子棋 Minimax Alpha-Beta 演算法

這是一個使用 Minimax + Alpha-Beta 剪枝的五子棋 AI 實作。

## 功能特色

- ✅ **完整的五子棋規則** (11×11 棋盤，五子連線獲勝)
- ✅ **Minimax + Alpha-Beta 剪枝** (可調整搜索深度 1-4)
- ✅ **智能評估函數** (考慮進攻與防守的雙重威脅)
- ✅ **高效剪枝優化** (鄰近區域搜索 + 走法排序)
- ✅ **圖形化對戰介面** (GUI 可點擊下棋)
- ✅ **詳細統計數據** (搜索節點數、剪枝率、耗時等)
- ✅ **實驗框架** (可批量測試不同配置)

## 快速開始

### 1. 環境需求

```bash
# 只需要 Python 標準庫
Python 3.7+
numpy
tkinter (通常內建)
```

### 2. 執行方式

#### GUI 圖形介面對戰 (推薦)
```bash
python gui_play.py
```
- 點擊「Human First」或「AI First」開始遊戲
- 直接點擊棋盤格子下棋
- 遊戲結束後顯示 AI 搜索統計數據

#### CLI 命令列對戰
```bash
python main.py
```
- 選擇先後手 (X/O)
- 輸入座標下棋，例如：`5 5`

## 檔案說明

### 核心模組
- **board.py** - 棋盤邏輯與規則
  - `BoardConfig`: 棋盤配置 (寬高、連線數)
  - `GomokuBoard`: 棋盤狀態管理、勝負判定
  
- **eval.py** - 評估函數
  - `evaluate_v1`: 簡單版 (指數計分)
  - `evaluate_v2`: 進階版 (開放三子、防守加成)
  
- **agents.py** - AI 代理
  - `RandomAgent`: 隨機走法
  - `HumanAgent`: 人類玩家
  - `MinimaxAlphaBetaAgent`: Minimax + Alpha-Beta AI
    - `depth`: 搜索深度 (建議 2-3)
    - `neighbor_radius`: 鄰近區域半徑 (建議 1)
    - `eval_fn`: 評估函數 (建議 evaluate_v2)
  
- **game.py** - 遊戲流程控制

### 對戰介面
- **gui_play.py** - 圖形化介面 (Tkinter)
- **main.py** - 命令列介面

### 實驗工具
- **experiments.py** - 基礎實驗 (depth 1-2, 快速測試)
- **experiments_deep.py** - 深度實驗 (depth 1-4, 完整測試)

## 使用範例

### 自訂 AI 配置

```python
from board import BoardConfig, GomokuBoard
from agents import MinimaxAlphaBetaAgent
from eval import evaluate_v2
from game import play_game

# 配置棋盤 (11×11, 五子連線)
cfg = BoardConfig(width=11, height=11, n_in_row=5)
board = GomokuBoard(cfg)

# 創建 AI (深度 3, 使用 v2 評估函數)
ai = MinimaxAlphaBetaAgent(
    depth=3, 
    eval_fn=evaluate_v2,
    neighbor_radius=1
)

# AI vs AI 對戰
from agents import RandomAgent
random_ai = RandomAgent()
winner = play_game(board, ai, random_ai, show=True)
print(f"Winner: {winner}")
```

### 批量實驗

```python
# 修改 experiments.py 中的參數
depths = [1, 2, 3]  # 測試不同深度
n_games = 10        # 每組 10 局

# 執行實驗
python experiments.py

# 結果輸出到 results.csv
```

## 性能數據 (9×9 棋盤 vs Random)

| Depth | 平均節點數 | 平均耗時 | 剪枝率 | 勝率 |
|-------|-----------|---------|--------|------|
| 1     | 30        | 5ms     | 0%     | 100% |
| 2     | 66        | 108ms   | 48%    | 100% |
| 3     | 1,108     | 293ms   | 2.7%   | 100% |
| 4     | 2,597     | 4.9s    | 49.5%  | 100% |

## 核心算法

### Minimax + Alpha-Beta 剪枝
```python
def _minimax(board, depth, alpha, beta, player):
    # 終止條件：達到深度或遊戲結束
    if depth == 0 or board.is_game_over():
        return evaluate(board, player)
    
    # 生成候選走法（只考慮鄰近區域）
    moves = gen_candidate_moves(board, radius=1)
    
    # 走法排序（提高剪枝效率）
    moves = order_moves(board, moves, player)
    
    # Alpha-Beta 搜索
    for move in moves:
        board.do_move(move)
        score = -_minimax(board, depth-1, -beta, -alpha, -player)
        board.undo_move()
        
        if score > alpha:
            alpha = score
        if alpha >= beta:
            prunes += 1  # 記錄剪枝次數
            break
    
    return alpha
```

### 評估函數 v2 (evaluate_v2)
```python
# 權重配置
W_1 = 1        # 單子
W_2 = 8        # 兩子
W_3 = 80       # 三子
W_3_OPEN = 200 # 開放三子（兩端都沒被擋）
DEF_MULT = 1.2 # 防守加成

# 計算方式
score = 0
for window in all_windows(board):
    pc = count_player_stones(window)
    opp_c = count_opponent_stones(window)
    
    if pc == 3 and is_open(window):
        score += W_3_OPEN  # 開放三子威脅最大
    elif pc > 0 and opp_c == 0:
        score += weights[pc]
    
    # 防守分數
    if opp_c > 0:
        score -= weights[opp_c] * DEF_MULT
```

## 優化技巧

1. **鄰近區域搜索** (neighbor_radius=1)
   - 只搜索已有棋子周圍 1 格內的空位
   - 大幅減少分支因子 (從 121 降到 ~35)

2. **走法排序** (Move Ordering)
   - 先評估所有候選走法
   - 優先搜索評分高的走法
   - 提升剪枝效率 (深度 2 剪枝率達 48%)

3. **評估函數調優**
   - 開放三子給高分 (W_3_OPEN=200)
   - 防守加成 (DEF_MULT=1.2)
   - 同時考慮進攻與防守

## 對戰其他 AI

如果你想讓這個 AI 對戰其他演算法（如 AlphaZero、MCTS 等）：

### 需要對方提供的介面
```python
class YourAI:
    def choose_move(self, board: GomokuBoard) -> tuple[int, int]:
        """
        輸入：GomokuBoard 物件
        輸出：(x, y) 座標
        """
        # 你的 AI 邏輯
        return (x, y)
```

### 整合方式
```python
from board import GomokuBoard, BoardConfig
from game import play_game
from agents import MinimaxAlphaBetaAgent
from eval import evaluate_v2

# 你的 Minimax AI
minimax_ai = MinimaxAlphaBetaAgent(depth=3, eval_fn=evaluate_v2)

# 對方的 AI (需要提供 choose_move 方法)
opponent_ai = YourAI()

# 對戰
cfg = BoardConfig(width=11, height=11, n_in_row=5)
board = GomokuBoard(cfg)
winner = play_game(board, minimax_ai, opponent_ai, show=True)
```

## 統計數據說明

每次 AI 下棋後會記錄：
- **nodes**: 搜索的總節點數
- **prunes**: Alpha-Beta 剪枝次數
- **prune_ratio**: 剪枝率 = prunes / (nodes + prunes)
- **avg_branching**: 平均分支因子
- **time_ms**: 耗時（毫秒）

## 常見問題

**Q: Depth 要設多少？**
- Depth=2: 約 100ms，適合快速對戰
- Depth=3: 約 300ms，平衡速度與強度 (推薦)
- Depth=4: 約 5s，非常強但較慢

**Q: 為什麼 depth=3 的剪枝率只有 2.7%？**
- 因為對手是隨機 AI，走法無序
- 對戰強 AI 時剪枝率會提升
- Depth=4 剪枝率回升到 49.5%

**Q: 可以改成其他棋盤大小嗎？**
```python
# 修改 BoardConfig
cfg = BoardConfig(width=15, height=15, n_in_row=5)  # 15×15
cfg = BoardConfig(width=9, height=9, n_in_row=5)    # 9×9
```

## 授權與使用

這是一個教學用專案，歡迎自由使用和修改。如果用於比賽或作業，請註明來源。

## 聯絡方式

有任何問題歡迎討論！

---

**Enjoy playing! 🎮**
