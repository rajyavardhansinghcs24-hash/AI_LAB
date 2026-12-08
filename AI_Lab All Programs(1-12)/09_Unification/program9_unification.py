"""Program 9: First-Order Logic Unification (Python 3)."""
import re

# Variables are explicitly named so lowercase constants (a, b) stay constants.
VARIABLES = {'x', 'y', 'z', 'u', 'v', 'w'}


def parse(expression):
    """Convert a term or predicate into a nested tuple or a symbol."""
    tokens = re.findall(r'[A-Za-z_][A-Za-z_0-9]*|\d+|[(),]|[^\s]', expression)
    pos = 0

    def term():
        nonlocal pos
        if pos >= len(tokens) or not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*|\d+', tokens[pos]):
            raise ValueError('Expected a term or predicate name.')
        name = tokens[pos]
        pos += 1
        if pos < len(tokens) and tokens[pos] == '(':
            pos += 1
            args = [term()]
            while pos < len(tokens) and tokens[pos] == ',':
                pos += 1
                args.append(term())
            if pos >= len(tokens) or tokens[pos] != ')':
                raise ValueError('Missing closing parenthesis.')
            pos += 1
            return (name, tuple(args))
        return name

    result = term()
    if pos != len(tokens):
        raise ValueError('Unexpected tokens after expression.')
    return result


def format_term(t):
    if isinstance(t, tuple):
        return t[0] + '(' + ', '.join(map(format_term, t[1])) + ')'
    return t


def is_variable(t, variables):
    return isinstance(t, str) and t in variables


def substitute(t, theta):
    if isinstance(t, tuple):
        return (t[0], tuple(substitute(a, theta) for a in t[1]))
    if t in theta:
        return substitute(theta[t], theta)
    return t


def occurs(variable, t):
    if isinstance(t, tuple):
        return any(occurs(variable, a) for a in t[1])
    return variable == t


def unify(expression1, expression2, variables=None):
    """Return the most general unifier, or None if unification fails."""
    variables = VARIABLES if variables is None else set(variables)
    equations = [(parse(expression1), parse(expression2))]
    theta = {}

    while equations:
        s, t = equations.pop(0)
        s, t = substitute(s, theta), substitute(t, theta)
        if s == t:
            continue

        if is_variable(t, variables) and not is_variable(s, variables):
            s, t = t, s

        if is_variable(s, variables):
            if occurs(s, t):
                return None
            theta[s] = t
            theta = {v: substitute(value, theta) for v, value in theta.items()}
        elif isinstance(s, tuple) and isinstance(t, tuple):
            if s[0] != t[0] or len(s[1]) != len(t[1]):
                return None
            equations.extend(zip(s[1], t[1]))
        else:
            return None

    return theta


def display_result(result):
    if result is None:
        print('FAILURE: Unification is not possible.')
    else:
        bindings = ', '.join(f'{v} / {format_term(t)}' for v, t in result.items())
        print('MGU: theta = {' + bindings + '}')
        print('Result: Unification successful.')


TEST_CASES = [
    ('Successful unification with two variables', 'P(x, a)', 'P(b, y)', {'x': 'b', 'y': 'a'}),
    ('Successful unification with predicate arguments', 'Knows(John, x)', 'Knows(y, Mary)', {'y': 'John', 'x': 'Mary'}),
    ('Successful unification with compound terms', 'f(x, g(a))', 'f(g(y), g(a))', {'x': 'g(y)'}),
    ('Inconsistent variable substitution', 'Loves(x, x)', 'Loves(John, Mary)', None),
    ('Occurs check', 'x', 'f(x)', None),
]


def run_test_cases():
    passed = 0
    for i, (name, e1, e2, expected) in enumerate(TEST_CASES, 1):
        print(f'\nTest Case {i}: {name}')
        print('Expression 1:', e1)
        print('Expression 2:', e2)
        result = unify(e1, e2)
        display_result(result)
        actual = None if result is None else {v: format_term(t) for v, t in result.items()}
        success = actual == expected
        print('Test:', 'PASSED' if success else 'FAILED')
        passed += success
    print(f'\n{passed}/{len(TEST_CASES)} test cases passed.')
    return passed


def main():
    print('First-Order Logic Unification')
    print('1. Enter custom expressions')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    if choice == '1':
        e1 = input('Expression 1: ')
        e2 = input('Expression 2: ')
        names = input('Variable names separated by commas (Enter for x,y,z,u,v,w): ').strip()
        variables = {v.strip() for v in names.split(',') if v.strip()} if names else VARIABLES
        try:
            display_result(unify(e1, e2, variables))
        except ValueError as error:
            print('Invalid input:', error)
    elif choice == '2':
        run_test_cases()
    else:
        print('Invalid choice.')


if __name__ == '__main__':
    main()
