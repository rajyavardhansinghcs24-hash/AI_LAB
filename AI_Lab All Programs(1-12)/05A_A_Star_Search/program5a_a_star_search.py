"""AI Lab Program 5(a): A* Search Algorithm."""
import heapq
import math


def a_star(graph, heuristic, start, goal):
    if start not in graph or goal not in graph:
        return None, None
    queue = [(heuristic[start], 0, start)]
    g = {start: 0}
    parent = {start: None}

    while queue:
        _, cost, node = heapq.heappop(queue)
        if cost != g[node]:
            continue
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return path[::-1], cost

        for neighbour, weight in graph[node].items():
            new_cost = cost + weight
            if new_cost < g.get(neighbour, float('inf')):
                g[neighbour] = new_cost
                parent[neighbour] = node
                f = new_cost + heuristic[neighbour]
                heapq.heappush(queue, (f, new_cost, neighbour))
    return None, None


GRAPH = {
    'A': {'B': 1, 'C': 2, 'H': 7},
    'B': {'D': 4, 'E': 6},
    'C': {'F': 3, 'G': 2},
    'D': {'E': 7},
    'E': {},
    'F': {'H': 1},
    'G': {'H': 2},
    'H': {}
}
HEURISTIC = {'A': 5, 'B': 3, 'C': 4, 'D': 2,
             'E': 6, 'F': 3, 'G': 1, 'H': 0}
DISCONNECTED = {'A': {'B': 2}, 'B': {'A': 2}, 'C': {}}
DISCONNECTED_H = {'A': 2, 'B': 1, 'C': 0}


def display(graph, heuristic, start, goal):
    if start not in graph:
        print('Invalid start node:', start)
    elif goal not in graph:
        print('Goal node does not exist:', goal)
    else:
        path, cost = a_star(graph, heuristic, start, goal)
        if path is None:
            print('No path exists')
        else:
            print('Path:', ' -> '.join(path))
            print('Total cost:', cost)


def run_tests():
    cases = [
        ('Find the optimal path', GRAPH, HEURISTIC, 'A', 'H', 6),
        ('Start is the goal', GRAPH, HEURISTIC, 'A', 'A', 0),
        ('Intermediate node', GRAPH, HEURISTIC, 'A', 'D', 5),
        ('Another branch', GRAPH, HEURISTIC, 'A', 'F', 5),
        ('Goal does not exist', GRAPH, HEURISTIC, 'A', 'Z', None),
        ('Disconnected goal', DISCONNECTED, DISCONNECTED_H, 'A', 'C', None),
        ('Direct versus alternative path', GRAPH, HEURISTIC, 'A', 'H', 6),
        ('Invalid start node', GRAPH, HEURISTIC, 'X', 'H', None),
    ]
    passed = 0
    for i, (name, graph, h, start, goal, expected) in enumerate(cases, 1):
        print(f'\nTest Case {i}: {name}')
        print(f'Start: {start}, Goal: {goal}')
        display(graph, h, start, goal)
        path, cost = a_star(graph, h, start, goal)
        valid = cost == expected and (path is None if expected is None else
                path is not None and path[0] == start and path[-1] == goal and
                sum(graph[a][b] for a, b in zip(path, path[1:])) == cost)
        print('PASS' if valid else 'FAIL')
        passed += int(valid)
    print(f'\n{passed}/{len(cases)} test cases passed.')


def custom_graph():
    nodes = input('Enter node names separated by spaces: ').upper().split()
    if not nodes or len(set(nodes)) != len(nodes):
        raise ValueError('Enter distinct node names.')
    graph = {node: {} for node in nodes}
    heuristic = {}
    for node in nodes:
        heuristic[node] = float(input(f'Heuristic for {node}: '))
        if heuristic[node] < 0 or not math.isfinite(heuristic[node]):
            raise ValueError('Heuristics must be finite and nonnegative.')
    count = int(input('Number of directed edges: '))
    if count < 0:
        raise ValueError('Number of edges must be nonnegative.')
    print('Enter each edge as: source destination cost')
    for _ in range(count):
        source, destination, weight = input().upper().split()
        weight = float(weight)
        if source not in graph or destination not in graph or weight < 0 or not math.isfinite(weight):
            raise ValueError('Invalid edge or cost.')
        graph[source][destination] = weight
    return graph, heuristic


def main():
    print('A* Search Algorithm')
    print('1. Use lab graph with custom start and goal')
    print('2. Run all lab test cases')
    print('3. Enter a custom graph')
    choice = input('Enter choice: ').strip()
    if choice == '2':
        run_tests()
    elif choice in ('1', '3'):
        try:
            graph, heuristic = (GRAPH, HEURISTIC) if choice == '1' else custom_graph()
            start = input('Enter start node: ').strip().upper()
            goal = input('Enter goal node: ').strip().upper()
            display(graph, heuristic, start, goal)
        except ValueError as error:
            print('Invalid input:', error)
    else:
        print('Invalid choice')


if __name__ == '__main__':
    main()
