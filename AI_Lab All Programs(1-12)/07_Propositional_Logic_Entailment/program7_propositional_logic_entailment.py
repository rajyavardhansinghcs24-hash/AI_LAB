"""Program 7: Propositional Logic Entailment using truth-table checking.
Operators: NOT (~, ¬), AND (&, ∧), OR (|, ∨), IMPLIES (->, →), IFF (<->, ↔).
Enter KB statements separated by commas. No external packages required.
"""
import re
from itertools import product


def parse(expression):
    """Convert a logical expression into an expression tree."""
    pattern = r'\s*(<->|<=>|->|=>|[()~!&|¬∧∨→↔]|[A-Za-z_][A-Za-z_0-9]*)'
    aliases = {'~': 'NOT', '!': 'NOT', '¬': 'NOT', '&': 'AND',
               '∧': 'AND', '|': 'OR', '∨': 'OR', '->': 'IMPLIES',
               '=>': 'IMPLIES', '→': 'IMPLIES', '<->': 'IFF',
               '<=>': 'IFF', '↔': 'IFF'}
    tokens = []
    expression = expression.strip()
    while expression:
        match = re.match(pattern, expression)
        if not match:
            raise ValueError('Invalid expression near: ' + expression)
        token = match.group(1)
        tokens.append(aliases.get(token, token.upper()))
        expression = expression[match.end():]

    pos = 0
    precedence = {'IFF': 1, 'IMPLIES': 2, 'OR': 3, 'AND': 4}

    def read(min_prec=1):
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError('Incomplete expression')
        token = tokens[pos]
        pos += 1
        if token == 'NOT':
            left = ('NOT', read(5))
        elif token == '(':
            left = read()
            if pos >= len(tokens) or tokens[pos] != ')':
                raise ValueError('Missing closing parenthesis')
            pos += 1
        elif token in precedence or token == ')':
            raise ValueError('Unexpected token: ' + token)
        else:
            left = token
        while pos < len(tokens):
            op = tokens[pos]
            p = precedence.get(op, 0)
            if p < min_prec:
                break
            pos += 1
            right = read(p if op == 'IMPLIES' else p + 1)
            left = (op, left, right)
        return left

    tree = read()
    if pos != len(tokens):
        raise ValueError('Unexpected token: ' + tokens[pos])
    return tree


def symbols(tree):
    if isinstance(tree, str):
        return set() if tree in ('TRUE', 'FALSE') else {tree}
    return set().union(*(symbols(child) for child in tree[1:]))


def evaluate(tree, assignment):
    if isinstance(tree, str):
        if tree == 'TRUE':
            return True
        if tree == 'FALSE':
            return False
        return assignment[tree]
    op = tree[0]
    a = evaluate(tree[1], assignment)
    if op == 'NOT':
        return not a
    b = evaluate(tree[2], assignment)
    if op == 'AND':
        return a and b
    if op == 'OR':
        return a or b
    if op == 'IMPLIES':
        return (not a) or b
    if op == 'IFF':
        return a == b


def check_entailment(kb, query):
    kb = [parse(statement) for statement in kb]
    query = parse(query)
    names = sorted(set().union(symbols(query), *(symbols(s) for s in kb)))
    for values in product([True, False], repeat=len(names)):
        assignment = dict(zip(names, values))
        if all(evaluate(s, assignment) for s in kb):
            if not evaluate(query, assignment):
                return False, assignment
    return True, None


def display(kb, query):
    print('Knowledge Base:', ', '.join(kb) or '(empty)')
    print('Query:', query)
    entailed, counterexample = check_entailment(kb, query)
    print('ENTAILED' if entailed else 'NOT ENTAILED')
    if counterexample is not None:
        print('Counterexample:', ', '.join(
            f'{key} = {str(value).upper()}'
            for key, value in counterexample.items()))
    return entailed, counterexample


def run_test_cases():
    cases = [
        (['P'], 'P', True, None),
        (['P -> Q', 'P'], 'Q', True, None),
        (['P OR Q'], 'P', False, {'P': False, 'Q': True}),
        (['P AND Q'], 'Q', True, None),
        (['P -> Q'], 'P', False, {'P': False, 'Q': True}),
    ]
    passed = 0
    for i, (kb, query, expected, example) in enumerate(cases, 1):
        print(f'\nTest Case {i}')
        result, counter = display(kb, query)
        # Multiple counterexamples may be valid; check the manual's example too.
        valid_example = example is None or (
            all(evaluate(parse(s), example) for s in kb)
            and not evaluate(parse(query), example))
        ok = result == expected and valid_example
        print('PASS' if ok else 'FAIL')
        passed += ok
    print(f'\n{passed}/{len(cases)} test cases passed.')
    return passed


def main():
    print('Propositional Logic Entailment')
    print('1. Enter custom knowledge base and query')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    if choice == '1':
        print('Operators: NOT, AND, OR, ->, <-> (parentheses supported)')
        kb = [s.strip() for s in input('Enter KB statements (comma-separated): ').split(',') if s.strip()]
        query = input('Enter query: ')
        try:
            display(kb, query)
        except ValueError as error:
            print('Invalid input:', error)
    elif choice == '2':
        run_test_cases()
    else:
        print('Invalid choice')


if __name__ == '__main__':
    main()
