# Program 1: Tic-Tac-Toe using Minimax
# Human = X, Computer = O, Empty = _

WIN_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
             (0, 3, 6), (1, 4, 7), (2, 5, 8),
             (0, 4, 8), (2, 4, 6)]


def display(board):
    for i in range(0, 9, 3):
        print(' '.join(board[i:i + 3]))


def win(board, player):
    return any(all(board[i] == player for i in line)
               for line in WIN_LINES)


def minimax(board, maximizing, depth=0):
    if win(board, 'O'):
        return 10 - depth
    if win(board, 'X'):
        return depth - 10
    if '_' not in board:
        return 0

    player = 'O' if maximizing else 'X'
    scores = []
    for i in range(9):
        if board[i] == '_':
            board[i] = player
            scores.append(minimax(board, not maximizing, depth + 1))
            board[i] = '_'

    return max(scores) if maximizing else min(scores)


def best_move(board):
    if win(board, 'X') or win(board, 'O') or '_' not in board:
        return None
    best_score = float('-inf')
    move = None
    for i in range(9):
        if board[i] == '_':
            board[i] = 'O'
            score = minimax(board, False, 1)
            board[i] = '_'
            if score > best_score:
                best_score, move = score, i
    return move


def result(board):
    if win(board, 'O'):
        return 'Computer Wins'
    if win(board, 'X'):
        return 'Human Player Wins'
    if '_' not in board:
        return 'Game Draw'
    return None


def computer_move(board):
    i = best_move(board)
    if i is not None:
        board[i] = 'O'
        print(f'Computer places O in position ({i // 3 + 1},{i % 3 + 1})')
    display(board)
    if result(board):
        print(result(board))


def play():
    board = ['_'] * 9
    display(board)
    while not result(board):
        try:
            r, c = map(int, input('Enter row and column (1-3): ').split())
            if not (1 <= r <= 3 and 1 <= c <= 3):
                raise ValueError
            i = (r - 1) * 3 + c - 1
            if board[i] != '_':
                raise ValueError
        except ValueError:
            print('Invalid move. Try again.')
            continue
        board[i] = 'X'
        display(board)
        if result(board):
            print(result(board))
            break
        computer_move(board)


def test_cases():
    cases = [
        ('Computer Winning Move', 'OO_XX____', 2, 'Computer Wins'),
        ('Computer Must Block', 'XX_O_____', 2, None),
        ('Draw', 'XOXXOOOX_', 8, 'Game Draw')
    ]
    for n, (name, state, expected_move, expected_result) in enumerate(cases, 1):
        print(f'\nTest Case {n}: {name}')
        board = list(state)
        display(board)
        move = best_move(board)
        computer_move(board)
        assert move == expected_move and result(board) == expected_result
        if n == 2:
            print("Human's winning move is blocked.")
        print('PASS')


if __name__ == '__main__':
    print('1. Play Tic-Tac-Toe')
    print('2. Run all lab test cases')
    print('3. Enter a custom board (computer to move)')
    choice = input('Enter choice: ').strip()
    if choice == '1':
        play()
    elif choice == '2':
        test_cases()
    elif choice == '3':
        board = []
        print('Enter three rows using X, O and _:')
        for _ in range(3):
            row = input().replace(' ', '').upper()
            if len(row) != 3 or any(c not in 'XO_' for c in row):
                print('Invalid row.')
                break
            board.extend(row)
        if len(board) == 9:
            computer_move(board)
    else:
        print('Invalid choice.')
