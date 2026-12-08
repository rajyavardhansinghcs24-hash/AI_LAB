"""AI Lab Program 6: Simulated Annealing (minimization)."""
import math
import random


def objective(x):
    return (x - 3) ** 2


def simulated_annealing(initial_state, temperature, cooling_rate,
                        minimum_temperature, max_iterations, seed=None):
    if not all(map(math.isfinite, (initial_state, temperature,
                                  cooling_rate, minimum_temperature))):
        raise ValueError('Inputs must be finite numbers.')
    if not (temperature > 0 and minimum_temperature > 0
            and 0 < cooling_rate < 1 and max_iterations >= 0):
        raise ValueError('Use positive temperatures, cooling rate between 0 and 1, and nonnegative iterations.')

    rng = random.Random(seed)
    current = best = initial_state
    current_cost = best_cost = objective(current)

    for _ in range(max_iterations):
        if temperature <= minimum_temperature:
            break

        # Generate a random neighbour within one unit of current state.
        candidate = current + rng.uniform(-1, 1)
        candidate_cost = objective(candidate)
        delta = candidate_cost - current_cost

        # Accept improvements; occasionally accept worse states.
        if delta < 0 or rng.random() < math.exp(-delta / temperature):
            current, current_cost = candidate, candidate_cost

        if current_cost < best_cost:
            best, best_cost = current, current_cost

        temperature *= cooling_rate

    return best, best_cost


def display(result):
    x, cost = result
    print(f'Best State (x): {x:.6f}')
    print(f'Minimum Function Value: {cost:.8f}')


TEST_CASES = [
    ('Initial state at optimum', (3, 100, .95, .01, 500, 1), ('3.000000', '0.00000000')),
    ('Initial state below optimum', (-5, 100, .95, .01, 500, 42), ('2.997881', '0.00000449')),
    ('Initial state above optimum', (9, 100, .95, .01, 500, 7), ('2.993599', '0.00004097')),
    ('Low initial temperature', (0, 1, .9, .01, 500, 10), ('2.995676', '0.00001870')),
    ('Fast cooling schedule', (10, 100, .5, .01, 100, 21), ('5.895203', '8.38220061')),
]


def run_test_cases():
    passed = 0
    for i, (name, args, expected) in enumerate(TEST_CASES, 1):
        print(f'\nTest Case {i}: {name}')
        result = simulated_annealing(*args)
        display(result)
        actual = (f'{result[0]:.6f}', f'{result[1]:.8f}')
        ok = actual == expected
        print('PASS' if ok else f'FAIL (expected {expected})')
        passed += ok
    print(f'\n{passed}/{len(TEST_CASES)} test cases passed.')


def main():
    print('Simulated Annealing Algorithm')
    print('Objective: f(x) = (x - 3)^2')
    print('1. Enter custom input')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    if choice == '2':
        run_test_cases()
    elif choice == '1':
        try:
            x = float(input('Initial state: '))
            t = float(input('Initial temperature: '))
            rate = float(input('Cooling rate: '))
            t_min = float(input('Minimum temperature: '))
            n = int(input('Maximum iterations: '))
            seed = input('Random seed (blank for random): ').strip()
            display(simulated_annealing(x, t, rate, t_min, n,
                                        int(seed) if seed else None))
        except ValueError as error:
            print('Invalid input:', error)
    else:
        print('Invalid choice.')


if __name__ == '__main__':
    main()
