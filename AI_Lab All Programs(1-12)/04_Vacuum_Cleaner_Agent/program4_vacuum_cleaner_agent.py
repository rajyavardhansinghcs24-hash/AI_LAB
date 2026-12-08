# Program 4: Vacuum Cleaner Agent


def vacuum_agent(location, rooms):
    """Choose an action based on the location and room status."""
    if rooms[location] == 'Dirty':
        return 'SUCK'
    elif rooms['A'] == 'Dirty':
        return 'LEFT'
    elif rooms['B'] == 'Dirty':
        return 'RIGHT'
    return 'NO-OP'


def simulate(location, status_a, status_b):
    rooms = {'A': status_a, 'B': status_b}
    actions = []
    print(f'Initial: Location={location}, A={rooms["A"]}, B={rooms["B"]}')

    while True:
        action = vacuum_agent(location, rooms)
        actions.append(action)

        if action == 'SUCK':
            rooms[location] = 'Clean'
        elif action == 'LEFT':
            location = 'A'
        elif action == 'RIGHT':
            location = 'B'

        print(f'{action}: Location={location}, A={rooms["A"]}, B={rooms["B"]}')
        if action == 'NO-OP':
            break

    print('Final location:', location)
    print('Final status: A =', rooms['A'], ', B =', rooms['B'])
    return actions, location, rooms


# All seven test cases from the lab manual.
TEST_CASES = [
    ('A', 'Dirty', 'Dirty', ['SUCK', 'RIGHT', 'SUCK', 'NO-OP'], 'B'),
    ('A', 'Clean', 'Dirty', ['RIGHT', 'SUCK', 'NO-OP'], 'B'),
    ('B', 'Clean', 'Clean', ['NO-OP'], 'B'),
    ('B', 'Dirty', 'Dirty', ['SUCK', 'LEFT', 'SUCK', 'NO-OP'], 'A'),
    ('B', 'Dirty', 'Clean', ['LEFT', 'SUCK', 'NO-OP'], 'A'),
    ('B', 'Clean', 'Dirty', ['SUCK', 'NO-OP'], 'B'),
    ('A', 'Clean', 'Clean', ['NO-OP'], 'A'),
]


def run_test_cases():
    passed = 0
    for i, (location, a, b, expected, final_location) in enumerate(TEST_CASES, 1):
        print(f'\nTest Case {i}')
        actions, end, rooms = simulate(location, a, b)
        ok = (actions == expected and end == final_location
              and rooms == {'A': 'Clean', 'B': 'Clean'})
        print('Result:', 'PASS' if ok else 'FAIL')
        passed += ok
    print(f'\n{passed}/{len(TEST_CASES)} test cases passed.')


def main():
    print('Vacuum Cleaner Agent')
    print('1. Enter custom room states')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()

    if choice == '1':
        location = input('Initial location (A/B): ').strip().upper()
        a = input('Room A (Clean/Dirty): ').strip().capitalize()
        b = input('Room B (Clean/Dirty): ').strip().capitalize()
        if location not in ('A', 'B') or a not in ('Clean', 'Dirty') or b not in ('Clean', 'Dirty'):
            print('Invalid input. Use A/B and Clean/Dirty.')
            return
        simulate(location, a, b)
    elif choice == '2':
        run_test_cases()
    else:
        print('Invalid choice.')


if __name__ == '__main__':
    main()
