"""Program 5(b): Steepest-ascent hill climbing."""


def hill_climbing(graph, values, initial_state):
    if initial_state not in graph or initial_state not in values:
        raise ValueError('Invalid initial state')
    for node, neighbours in graph.items():
        if node not in values or any(n not in graph or n not in values for n in neighbours):
            raise ValueError('Missing node or evaluation value')
    current = initial_state
    path = [current]
    while graph[current]:
        best = current
        for neighbour in graph[current]:
            if values[neighbour] > values[best]:
                best = neighbour
        if best == current:
            break
        current = best
        path.append(current)
    return path, current, values[current]


def display(graph, values, start):
    try:
        path, state, value = hill_climbing(graph, values, start)
        print('Path:', ' -> '.join(path))
        print('Final state:', state)
        print('Evaluation value:', value)
    except ValueError as error:
        print(error)


def run_tests():
    small = {'A': ['B', 'C'], 'B': [], 'C': []}
    single = {'A': ['B'], 'B': []}
    local = {'A': ['B', 'C'], 'B': ['D'], 'C': ['E'], 'D': [], 'E': []}
    tests = [
        ('Normal hill climbing', {'A': ['B','C'], 'B': ['D','E'], 'C': ['F','G'], 'D': [], 'E': [], 'F': [], 'G': []}, {'A':2,'B':4,'C':5,'D':7,'E':6,'F':8,'G':9}, 'A', (['A','C','G'],'G',9)),
        ('Initial state is best', small, {'A':10,'B':5,'C':7}, 'A', (['A'],'A',10)),
        ('Single neighbour', single, {'A':3,'B':8}, 'A', (['A','B'],'B',8)),
        ('Local maximum', local, {'A':3,'B':8,'C':5,'D':6,'E':10}, 'A', (['A','B'],'B',8)),
        ('Plateau', small, {'A':5,'B':5,'C':5}, 'A', (['A'],'A',5)),
        ('Lower neighbours', small, {'A':9,'B':6,'C':4}, 'A', (['A'],'A',9)),
        ('Multiple neighbours', {'A':['B','C','D'],'B':[],'C':[],'D':[]}, {'A':2,'B':5,'C':9,'D':7}, 'A', (['A','C'],'C',9)),
        ('No neighbours', {'A':[]}, {'A':5}, 'A', (['A'],'A',5)),
        ('Invalid initial state', single, {'A':3,'B':8}, 'X', 'Invalid initial state'),
        ('Local versus global maximum', local, {'A':2,'B':8,'C':4,'D':6,'E':10}, 'A', (['A','B'],'B',8)),
    ]
    passed = 0
    for i, (name, graph, values, start, expected) in enumerate(tests, 1):
        print(f'\nTest case {i}: {name}')
        try:
            actual = hill_climbing(graph, values, start)
            path, state, value = actual
            print('Path:', ' -> '.join(path))
            print('Final state:', state)
            print('Evaluation value:', value)
        except ValueError as error:
            actual = str(error)
            print(actual)
        success = actual == expected
        print('PASS' if success else 'FAIL')
        passed += success
    print(f'\n{passed}/{len(tests)} test cases passed')
    return passed == len(tests)


def custom_input():
    graph, values = {}, {}
    n = int(input('Number of states: '))
    if n <= 0:
        raise ValueError('Number of states must be positive')
    for _ in range(n):
        node = input('State name: ').strip().upper()
        if not node or node in graph:
            raise ValueError('State names must be nonempty and unique')
        values[node] = float(input(f'Evaluation value of {node}: '))
        graph[node] = input(f'Neighbours of {node} (space-separated, blank for none): ').upper().split()
    start = input('Initial state: ').strip().upper()
    display(graph, values, start)


if __name__ == '__main__':
    print('Hill Climbing Algorithm')
    print('1. Enter a custom graph')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    if choice == '1':
        try:
            custom_input()
        except ValueError as error:
            print('Invalid input:', error)
    elif choice == '2':
        run_tests()
    else:
        print('Invalid choice')
