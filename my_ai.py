class HeartOthello:
    def __init__(self):
        # 探索の深さ（実行時間に合わせて調整する）
        self.EARLY_DEPTH = 4
        self.MIDDLE_DEPTH = 5
        self.LATE_DEPTH = 6
        self.ENDGAME_EMPTY = 8

        self.CORNERS = [(0, 0), (7, 0), (0, 7), (7, 7)]

        # ハートBの形を、見た目と同じ行単位で定義する
        heartB_rows = [
            [-1, -1, -1, -1, -1, -1, -1, -1],
            [-1,  1,  1, -1, -1,  1,  1, -1],
            [ 1,  1,  1,  1,  1,  1,  1,  1],
            [ 1,  1,  1,  1,  1,  1,  1,  1],
            [-1,  1,  1,  1,  1,  1,  1, -1],
            [-1, -1,  1,  1,  1,  1, -1, -1],
            [-1, -1, -1,  1,  1, -1, -1, -1],
            [-1, -1, -1, -1, -1, -1, -1, -1]
        ]

        # heartB[x][y] の形式に変換する
        self.heartB = [[heartB_rows[y][x] for y in range(8)] for x in range(8)]

        # 各列の中で、Aは1段上、Cは1段下にずらす
        self.heartA = [column[1:] + [-1] for column in self.heartB]
        self.heartC = [[-1] + column[:-1] for column in self.heartB]


    # 盤面の総合評価値を計算する
    # weights = (ハートの重み, 強さの重み)
    def evaluate(self,board, heart, weights):
        score = 0
        #my_stones = 0

        for x in range(8):
            for y in range(8):
                if board[x][y] == heart[x][y]:
                    score += 1
                #if board[x][y] == 1:
                    #my_stones += 1
        return score
        # 自分の石が全消しされた場合
        if my_stones == 0:
            return -10000

        heart_weight, strength_weight = weights

        # 最終盤はハートの一致度だけを評価（全消しを除く）
        if strength_weight == 0:
            return score

        # 合法手数の差：自分の選択肢を増やし、相手の選択肢を減らす
        my_moves = len(self.get_moves(board, 1))
        enemy_moves = len(self.get_moves(board, -1))
        strength = 15 * (my_moves - enemy_moves)

        # ここから追加
        for move in self.get_moves(board, -1):
            if tuple(move) in self.CORNERS:
                strength -= 60

        # 四隅と、四隅の近くの危険なマスを評価する
        for cx, cy in self.CORNERS:
            strength += 100 * board[cx][cy]

            # 角から盤面の内側へ向かう方向
            dx = 1 if cx == 0 else -1
            dy = 1 if cy == 0 else -1

            # 角が空いているときだけ、その隣の石を危険と判断する
            if board[cx][cy] == 0:
                # Xマス（角の斜め隣）
                strength -= 50 * board[cx + dx][cy + dy]
                # Cマス（角の縦・横隣）
                strength -= 25 * board[cx + dx][cy]
                strength -= 25 * board[cx][cy + dy]

        # 角から同じ色で連続している辺の石は反転されない
        stable_edges = set()
        for cx, cy in self.CORNERS:
            player = board[cx][cy]
            if player == 0:
                continue
            dx = 1 if cx == 0 else -1
            dy = 1 if cy == 0 else -1

            # 横方向と縦方向の辺を調べる
            for sx, sy in [(dx, 0), (0, dy)]:
                x, y = cx + sx, cy + sy
                while 0 <= x < 8 and 0 <= y < 8 and board[x][y] == player:
                    if (x, y) not in self.CORNERS:
                        stable_edges.add((x, y))
                    x += sx
                    y += sy

        # 確定した辺の石を評価（同じ石は二重に数えない）
        for x, y in stable_edges:
            strength += 10 * board[x][y]

        return score * heart_weight + strength * strength_weight

    # 反転できる石を調べる
    def get_flips(self,board, x, y, player):
        if board[x][y] != 0:
            return []

        directions = [
            [-1, -1], [0, -1], [1, -1],
            [-1,  0],          [1,  0],
            [-1,  1], [0,  1], [1,  1]
        ]
        flips = []

        for dx, dy in directions:
            nx = x + dx
            ny = y + dy
            line = []

            while 0 <= nx < 8 and 0 <= ny < 8 and board[nx][ny] == -player:
                line.append([nx, ny])
                nx += dx
                ny += dy

            if 0 <= nx < 8 and 0 <= ny < 8:
                if board[nx][ny] == player:
                    flips.extend(line)

        return flips


    # 合法手をすべて取得する
    def get_moves(self,board, player):
        moves = []
        for y in range(8):
            for x in range(8):
                if self.get_flips(board, x, y, player):
                    moves.append([x, y])
        return moves


    # 仮の盤面に石を置く
    def put_stone(self,board, move, player):
        new_board = [list(column) for column in board]
        x, y = move
        flips = self.get_flips(board, x, y, player)

        new_board[x][y] = player
        for fx, fy in flips:
            new_board[fx][fy] = player

        return new_board


    # 枝刈りを効率化するため、探索中は角の手から調べる
    # get_actionの最初の候補順は変更しない（同点時の仕様を維持）
    def order_moves(self,moves):
        corner_moves = []
        other_moves = []
        for move in moves:
            if tuple(move) in self.CORNERS:
                corner_moves.append(move)
            else:
                other_moves.append(move)
        return corner_moves + other_moves


    # 自分の手番（MAX）
    def maxlevel(self,board, depth, alpha, beta, heart, weights):
        if depth == 0:
            return self.evaluate(board, heart, weights)

        moves = self.get_moves(board, 1)
        if not moves:
            if not self.get_moves(board, -1):
                return self.evaluate(board, heart, weights)
            return self.minlevel(board, depth, alpha, beta, heart, weights)

        score_max = -float('inf')
        for move in self.order_moves(moves):
            new_board = self.put_stone(board, move, 1)
            score = self.minlevel(new_board, depth - 1, alpha, beta, heart, weights)

            if score >= beta:
                return score
            if score > score_max:
                score_max = score
                alpha = max(alpha, score_max)

        return score_max


    # 相手の手番（MIN）
    def minlevel(self,board, depth, alpha, beta, heart, weights):
        if depth == 0:
            return self.evaluate(board, heart, weights)

        moves = self.get_moves(board, -1)
        if not moves:
            if not self.get_moves(board, 1):
                return self.evaluate(board, heart, weights)
            return self.maxlevel(board, depth, alpha, beta, heart, weights)

        score_min = float('inf')
        for move in self.order_moves(moves):
            new_board = self.put_stone(board, move, -1)
            score = self.maxlevel(new_board, depth - 1, alpha, beta, heart, weights)

            if score <= alpha:
                return score
            if score < score_min:
                score_min = score
                beta = min(beta, score_min)

        return score_min

    # 次に打つ手を決定する
    # board[x][y]、合法手は[x, y]
    def get_action(self,board, moves):
        # 盤面をboard[x][y]の形式に変換する
        board = [[board[y][x] for y in range(8)] for x in range(8)]

        # 動作確認
        print("強化版AIを実行中")
        print("実行ファイル:", __file__)
        print("渡された合法手:", moves)
        print("自分で計算した合法手:", self.get_moves(board, 1))

        # 以下は今までの処理
        if len(moves) == 0:
            return None

        empty = 0
        for x in range(8):
            for y in range(8):
                if board[x][y] == 0:
                    empty += 1

        # 現在の盤面で探索の深さと重みを決める
        # 探索中は同じ重みを使う
        
        # 序盤
        if empty > 40:
            depth = self.EARLY_DEPTH
            weights = (1, 3)

        # 中盤前半
        elif empty > 30:
            depth = self.MIDDLE_DEPTH
            weights = (2, 2)

        # 中盤後半
        elif empty > 16:
            depth = self.MIDDLE_DEPTH
            weights = (12, 1)

        # 終盤
        elif empty > self.ENDGAME_EMPTY:
            depth = self.LATE_DEPTH
            weights = (30, 1)

        # 最終盤
        else:
            depth = empty
            weights = (1, 0)


        hearts = [self.heartA, self.heartB, self.heartC]
        matches = []
        best_moves = []

        # A、B、Cをそれぞれ独立して探索する
        for heart in hearts:
            best_score = -float('inf')
            best_move = None
            alpha = -float('inf')
            beta = float('inf')

            for move in moves:
                new_board = self.put_stone(board, move, 1)
                score = self.minlevel(new_board, depth - 1, alpha, beta, heart, weights)

                # 同点の場合は最初に見つかった手を残す
                if score > best_score:
                    best_score = score
                    best_move = move

                # 同じハート内で、今までの最善値を次の候補に引き継ぐ
                alpha = max(alpha, best_score)

            matches.append(best_score)
            best_moves.append(best_move)

        matchA, matchB, matchC = matches
        best_score = max(matchA, matchB, matchC)
        index = matches.index(best_score)
        next_move = best_moves[index]
        print("matchA:", matchA)
        print("matchB:", matchB)
        print("matchC:", matchC)
        print("選択した手:", next_move)
        return list(next_move)

"""
あなたの AI。このファイルの get_action を書き換えてください。
"""

import random

heartAI = HeartOthello()

def get_board_after_move(board, move):
    """
    合法手 move ([x, y]) を打った後の盤面を、新しい二次元配列で返す。

    board[y][x] は自分の石 = 1、相手の石 = -1、空き = 0。
    例: next_board = get_board_after_move(board, moves[0])
    元の board は変更しない。
    """
    height = len(board)
    """
    if height == 0: raise ValueError("board が空です。")
    """
    width = len(board[0])
    """
    if width == 0 or any(len(row) != width for row in board):
        raise ValueError("board は空でない長方形である必要があります。")
    """
    x, y = move
    """
    if not (0 <= x < width and 0 <= y < height) or board[y][x] != 0:
        raise ValueError(f"move は盤面上の空きマスである必要があります: {move}")
    """
    flips = []
    for dx, dy in (
        (-1, -1), (0, -1), (1, -1),
        (-1, 0),             (1, 0),
        (-1, 1),  (0, 1),  (1, 1),
    ):
        line = []
        nx, ny = x + dx, y + dy
        while 0 <= nx < width and 0 <= ny < height and board[ny][nx] == -1:
            line.append((nx, ny))
            nx += dx
            ny += dy

        if line and 0 <= nx < width and 0 <= ny < height and board[ny][nx] == 1:
            flips.extend(line)

    if not flips:
        raise ValueError(f"石をひっくり返せない手です: {move}")

    next_board = [row[:] for row in board]
    next_board[y][x] = 1
    for flip_x, flip_y in flips:
        next_board[flip_y][flip_x] = 1
    return next_board

def count_stone_board(board):
    myStone = 0
    enemyStone = 0

    for line in board:
        myStone += line.count(1)
        enemyStone += line.count(-1)

    return myStone,enemyStone

def get_action(board, moves):
    """次の一手を返す。

    board: 盤面。board[y][x] で、自分の石 = 1、相手の石 = -1、空き = 0。
    (黒番でも白番でも、自分の石が 1 になるようにそろえて渡されます)
    moves: 今打てる場所の一覧。[[x, y], [x, y], ...]
    x は列 (左から 0, 1, 2, ...)、y は行 (上から 0, 1, 2, ...)。

    戻り値: moves の中の 1 つ ([x, y])。
	"""
    boardLen = len(board)
    cornerPoses = [0,0],[boardLen - 1,boardLen -1],[0,boardLen -1],[boardLen-1,0]
    candidacyBoards = []
    for move in moves:
        #if move in cornerPoses:
            #return move
        
        candidacyBoards.append(BoardInfo(board,move))
    """
    weekPoses = []
    for pos in cornerPoses:
        for dx, dy in ((-1, -1),(0, -1),(1, -1),(-1, 0),(1, 0),(-1, 1),(0, 1),(1, 1)):
            weekCandidate = [pos[0]+dx,pos[1]+dy]
            if 0 < weekCandidate[0] and weekCandidate[0] < len(board):
                if 0 < weekCandidate[1] and weekCandidate[1] < len(board[0]):
                    weekPoses.append(weekCandidate)
    """
    candidacyBoards.sort(key=lambda board_info: board_info.diff, reverse=True)

    for nextboard in candidacyBoards:
        print(nextboard.diff)

    myStone,enemyStone = count_stone_board(board)
    
    if myStone >= enemyStone:
        return heartAI.get_action(board,moves)
        """
        # 角周りの弱いところは飛ばしたい
        candidacyBoards.sort(key=lambda board_info: board_info.weekScore,reverse=True)
        return candidacyBoards[-1].move
        """
    else:
        return heartAI.get_action(board,moves)#candidacyBoards[0].move
    
    """
    boardInfo = BoardInfo(board)
    candidacyBoards = []
    print(f"{boardInfo.myStone},{boardInfo.enemyStone}")
    for i in range(len(moves)):
        print(i)
        nextBoard = get_board_after_move(board,moves[i])
        candidacyBoards.append(BoardInfo(nextBoard))
        for j in nextBoard:
            print(j)
    """
    # 見本: 合法手の中からランダムに選ぶ
    # #print(moves)
    # 戦略1
    # #return moves[0]
    # 戦略2
    return moves[-1]
    # #return random.choice(moves)

class BoardInfo:
    def __init__(self,board,move):
        self.move = move

        nextBoard = get_board_after_move(board,move)
        self.myStone,self.enemyStone = count_stone_board(nextBoard)
        self.diff = self.myStone - self.enemyStone
        self.weekScore = 0
        
        height = len(board)
        for i in move:
            if i == 1:
                self.weekScore += 1
            elif i == height -2:
                self.weekScore += 1

        cornerPoints = [[0,0],[0,height -1],[height -1,0],[height -1,height-1]]
        for cornerPoint in cornerPoints:
            weekPoints = []
            for diff in ((-1, -1),(0, -1),(1, -1),(-1, 0),(1, 0),(-1, 1),(0, 1),(1, 1)):
                weekPoints.append([cornerPoint[0]+diff[0],cornerPoint[1]+diff[1]])

            for weekPoint in weekPoints:
                if weekPoint[0] == move[0]:
                    if weekPoint[1] == move[1]:
                        self.weekScore += 1