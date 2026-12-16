"""あなたの AI。このファイルの get_action を書き換えてください。
"""

import random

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
    cornerPoses = [0,0],[boardLen - 1,boardLen -1],[0,boardLen -1],[boardLen-1,0]
    boardLen = len(board)
    candidacyBoards = []
    for move in moves:
        if move in cornerPoses:
            return move
        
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
        # 角周りの弱いところは飛ばしたい
        candidacyBoards.sort(key=lambda board_info: board_info.weekScore,reverse=True)
        return candidacyBoards[-1].move
    else:
        return candidacyBoards[0].move
    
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