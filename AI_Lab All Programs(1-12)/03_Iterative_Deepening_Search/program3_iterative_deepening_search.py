# Program 3: Iterative Deepening Search (IDS)

def dls(graph, node, goal, limit, path):
    path = path + [node]
    if node == goal:
        return path
    if limit == 0:
        return None

    for child in graph.get(node, []):
        if child not in path:
            result = dls(graph, child, goal, limit - 1, path)
            if result is not None:
                return result
    return None


def ids(graph, start, goal, max_depth):
    for depth in range(max_depth + 1):
        result = dls(graph, start, goal, depth, [])
        if result is not None:
            return result
    return None


def display_result(path, max_depth):
    if path is not None:
        print('Goal found!')
        print('Solution path:', ' -> '.join(path))
        print('Depth:', len(path) - 1)
    else:
        print('Goal not found within maximum depth', max_depth)


def run_test_cases():
    graph1 = {'A': ['B', 'C'], 'B': [], 'C': []}
    graph2 = {'A': ['B', 'C'], 'B': ['D', 'E'],
              'C': ['F', 'G'], 'D': [], 'E': [], 'F': [], 'G': []}
    graph3 = {'A': ['B', 'C'], 'B': ['D'], 'C': ['E'],
              'D': [], 'E': []}

    tests = [
        (graph1, 'A', 'B', 3, ['A', 'B']),
        (graph2, 'A', 'G', 3, ['A', 'C', 'G']),
        (graph3, 'A', 'Z', 2, None),
        (graph2, 'A', 'G', 2, ['A', 'C', 'G']),
        (graph3, 'A', 'Z', 2, None)
    ]

    passed = 0
    for i, (graph, start, goal, max_depth, expected) in enumerate(tests, 1):
        print('\nTest Case', i)
        print('Graph:', graph)
        print('Start:', start, '| Goal:', goal, '| Maximum depth:', max_depth)
        result = ids(graph, start, goal, max_depth)
        display_result(result, max_depth)
        success = result == expected
        print('PASS' if success else 'FAIL')
        passed += success
    print(f'\n{passed}/{len(tests)} test cases passed.')


def custom_input():
    graph = {}
    n = int(input('Enter number of nodes: '))
    if n < 1:
        print('Number of nodes must be positive.')
        return
    print('Enter each node followed by its children, separated by spaces.')
    print('Example: A B C (for a leaf, enter just its name or D -)')
    for _ in range(n):
        parts = input().split()
        if not parts:
            print('Invalid node input.')
            return
        graph[parts[0]] = [child for child in parts[1:] if child != '-']

    start = input('Enter start node: ').strip()
    goal = input('Enter goal node: ').strip()
    max_depth = int(input('Enter maximum depth: '))
    if max_depth < 0:
        print('Maximum depth cannot be negative.')
        return
    if start not in graph:
        print('Invalid start node.')
        return
    display_result(ids(graph, start, goal, max_depth), max_depth)


if __name__ == '__main__':
    print('Iterative Deepening Search (IDS)')
    print('1. Enter a custom graph')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    try:
        if choice == '1':
            custom_input()
        elif choice == '2':
            run_test_cases()
        else:
            print('Invalid choice.')
    except ValueError:
        print('Invalid input. Enter a valid integer where required.')
