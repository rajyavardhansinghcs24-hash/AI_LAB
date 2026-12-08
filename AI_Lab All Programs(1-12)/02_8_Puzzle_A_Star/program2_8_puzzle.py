"""Program 2: 8-Puzzle using A* Search and Manhattan Distance."""

import heapq

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def display(board):
    for i in range(0, 9, 3):
        print(' '.join(str(x) if x else '_' for x in board[i:i + 3]))


def manhattan(board):
    distance = 0
    for i, tile in enumerate(board):
        if tile != 0:
            goal = tile - 1
            distance += abs(i // 3 - goal // 3) + abs(i % 3 - goal % 3)
    return distance


def neighbours(board):
    blank = board.index(0)
    row, col = divmod(blank, 3)
    for dr, dc, move in [(-1, 0, 'UP'), (1, 0, 'DOWN'),
                         (0, -1, 'LEFT'), (0, 1, 'RIGHT')]:
        r, c = row + dr, col + dc
        if 0 <= r < 3 and 0 <= c < 3:
            new = list(board)
            j = r * 3 + c
            new[blank], new[j] = new[j], new[blank]
            yield tuple(new), move


def solvable(board):
    tiles = [x for x in board if x != 0]
    inversions = sum(tiles[i] > tiles[j] for i in range(len(tiles))
                     for j in range(i + 1, len(tiles)))
    return inversions % 2 == 0


def a_star(start):
    start = tuple(start)
    if len(start) != 9 or set(start) != set(GOAL):
        raise ValueError('Use each tile from 1 to 8 and one blank exactly once.')
    if not solvable(start):
        return None

    # Priority queue stores (f, g, board), where f = g + h.
    frontier = [(manhattan(start), 0, start)]
    cost = {start: 0}
    parent = {start: (None, None)}

    while frontier:
        f, g, board = heapq.heappop(frontier)
        if g != cost[board]:
            continue
        if board == GOAL:
            path = []
            while parent[board][0] is not None:
                previous, move = parent[board]
                path.append((move, board))
                board = previous
            return path[::-1]

        for new, move in neighbours(board):
            new_g = g + 1
            if new_g < cost.get(new, float('inf')):
                cost[new] = new_g
                parent[new] = (board, move)
                heapq.heappush(frontier, (new_g + manhattan(new), new_g, new))
    return None


def solve(board):
    print('Initial State:')
    display(board)
    path = a_star(board)
    if path is None:
        print('No solution exists.')
        return None
    for i, (move, state) in enumerate(path, 1):
        print(f'\nMove {i}: {move}')
        display(state)
    print('\nGoal State Reached')
    print('Solution Cost =', len(path))
    return len(path)


def run_tests():
    tests = [
        ('One-Move Solution', (1, 2, 3, 4, 5, 6, 7, 0, 8), 1),
        ('Two-Move Solution', (1, 2, 3, 4, 0, 6, 7, 5, 8), 2),
        ('More Complex Solution', (1, 2, 3, 5, 0, 6, 4, 7, 8), 4)
    ]
    passed = 0
    for i, (name, board, expected) in enumerate(tests, 1):
        print(f'\n--- Test Case {i}: {name} ---')
        actual = solve(board)
        if actual == expected:
            print('PASS')
            passed += 1
        else:
            print('FAIL: Expected cost', expected)
    print(f'\n{passed}/{len(tests)} lab test cases passed.')


def main():
    print('8-Puzzle using A* Search')
    print('1. Enter a custom board')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    if choice == '1':
        print('Enter 3 rows (e.g. 1 2 3). Use 0 or _ for blank.')
        try:
            board = []
            for _ in range(3):
                row = input().strip().split()
                if len(row) != 3:
                    raise ValueError('Enter exactly 3 tiles per row.')
                board.extend(0 if x == '_' else int(x) for x in row)
            solve(tuple(board))
        except ValueError as error:
            print('Invalid input:', error)
    elif choice == '2':
        run_tests()
    else:
        print('Invalid choice.')


if __name__ == '__main__':
    main()
