"""AI Lab Program 8: Propositional Logic Resolution (Python 3)."""
import re
from itertools import combinations


# Parse logical expressions into a tree (no eval required).
def parse(expression):
    for old, new in [('¬', ' NOT '), ('∧', ' AND '), ('∨', ' OR '),
                     ('→', ' -> '), ('↔', ' <-> '), ('!', ' NOT '),
                     ('~', ' NOT '), ('&', ' AND '), ('|', ' OR ')]:
        expression = expression.replace(old, new)
    tokens = re.findall(r'<->|->|[A-Za-z][A-Za-z0-9_]*|[()]|[^\s]', expression)
    pos = 0

    def peek():
        return tokens[pos].upper() if pos < len(tokens) else ''

    def atom():
        nonlocal pos
        token = peek()
        if token == 'NOT':
            pos += 1
            return ('NOT', atom())
        if token == '(':
            pos += 1
            node = read(0)
            if peek() != ')':
                raise ValueError('Missing closing parenthesis')
            pos += 1
            return node
        if re.fullmatch(r'[A-Z][A-Z0-9_]*', token) and token not in ('AND', 'OR', 'IMPLIES', 'IFF'):
            pos += 1
            return token
        raise ValueError('Expected a proposition, NOT, or parenthesis')

    precedence = {'<->': 1, 'IFF': 1, '->': 2, 'IMPLIES': 2, 'OR': 3, 'AND': 4}
    aliases = {'IMPLIES': '->', 'IFF': '<->'}

    def read(level):
        nonlocal pos
        node = atom()
        while peek() in precedence and precedence[peek()] >= level:
            op = peek()
            pos += 1
            right = read(precedence[op] + (0 if op in ('->', 'IMPLIES') else 1))
            node = (aliases.get(op, op), node, right)
        return node

    tree = read(0)
    if pos != len(tokens):
        raise ValueError('Unexpected token: ' + tokens[pos])
    return tree


def eliminate(node):
    if isinstance(node, str):
        return node
    op = node[0]
    a = eliminate(node[1])
    if op == 'NOT':
        return ('NOT', a)
    b = eliminate(node[2])
    if op == '->':
        return ('OR', ('NOT', a), b)
    if op == '<->':
        return ('AND', ('OR', ('NOT', a), b), ('OR', ('NOT', b), a))
    return (op, a, b)


def nnf(node, negate=False):
    if isinstance(node, str):
        return ('NOT', node) if negate else node
    op = node[0]
    if op == 'NOT':
        return nnf(node[1], not negate)
    if negate:
        op = 'OR' if op == 'AND' else 'AND'
    return (op, nnf(node[1], negate), nnf(node[2], negate))


def complement(literal):
    return literal[1:] if literal.startswith('~') else '~' + literal


def tautology(clause):
    return any(complement(lit) in clause for lit in clause)


def cnf_clauses(node):
    if isinstance(node, str):
        return {frozenset([node])}
    op = node[0]
    if op == 'NOT':
        return {frozenset(['~' + node[1]])}
    a, b = cnf_clauses(node[1]), cnf_clauses(node[2])
    if op == 'AND':
        return a | b
    return {x | y for x in a for y in b if not tautology(x | y)}


def to_cnf(expression, negate=False):
    return cnf_clauses(nnf(eliminate(parse(expression)), negate))


def resolve(c1, c2):
    results = set()
    for lit in c1:
        opposite = complement(lit)
        if opposite in c2:
            resolvent = (c1 - {lit}) | (c2 - {opposite})
            if not tautology(resolvent):
                results.add(resolvent)
    return results


def show(clause):
    return ' OR '.join(sorted(clause)) if clause else '[] (empty clause)'


def clause_key(clause):
    return len(clause), sorted(clause)


def resolution_prove(kb, query, verbose=True):
    clauses = set()
    for statement in kb:
        clauses.update(to_cnf(statement))
    clauses.update(to_cnf(query, negate=True))
    clauses = {c for c in clauses if not tautology(c)}
    if verbose:
        print('Initial CNF clauses (KB + negated query):')
        for c in sorted(clauses, key=clause_key):
            print(' ', show(c))
    if frozenset() in clauses:
        if verbose:
            print('PROVED')
        return True
    checked = set()
    while True:
        new = set()
        for c1, c2 in combinations(sorted(clauses, key=clause_key), 2):
            pair = frozenset([c1, c2])
            if pair in checked:
                continue
            checked.add(pair)
            for r in sorted(resolve(c1, c2), key=clause_key):
                if r not in clauses and r not in new and verbose:
                    print(f'Resolve ({show(c1)}) with ({show(c2)}) => {show(r)}')
                if not r:
                    if verbose:
                        print('PROVED')
                    return True
                if r not in clauses:
                    new.add(r)
        if not new:
            if verbose:
                print('NOT PROVED')
            return False
        clauses.update(new)


TEST_CASES = [
    ('Direct fact', ['P'], 'P', True),
    ('One implication', ['P -> Q', 'P'], 'Q', True),
    ('Chain of implications', ['P -> Q', 'Q -> R', 'P'], 'R', True),
    ('Disjunctive knowledge', ['P OR Q', 'NOT P'], 'Q', True),
    ('Query not entailed', ['P -> Q'], 'P', False),
]


def run_tests():
    passed = 0
    for i, (name, kb, query, expected) in enumerate(TEST_CASES, 1):
        print(f'\nTest Case {i}: {name}')
        print('KB:', ', '.join(kb))
        print('Query:', query)
        actual = resolution_prove(kb, query)
        passed += actual == expected
        print('Test:', 'PASS' if actual == expected else 'FAIL')
    print(f'\n{passed}/{len(TEST_CASES)} test cases passed.')


def main():
    print('Propositional Logic Resolution')
    print('1. Enter custom knowledge base and query')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    if choice == '1':
        try:
            print('Operators: NOT, AND, OR, ->, <-> (parentheses supported)')
            kb = [s.strip() for s in input('Enter KB statements (comma separated): ').split(',') if s.strip()]
            query = input('Enter query: ').strip()
            resolution_prove(kb, query)
        except ValueError as error:
            print('Invalid input:', error)
    elif choice == '2':
        run_tests()
    else:
        print('Invalid choice')


if __name__ == '__main__':
    main()
