"""AI Lab Program 11: Forward reasoning using function-free FOL Horn rules.
Variables: x, y, z, u, v, w (optionally followed by digits), or ?name.
Facts must be ground; every conclusion variable must occur in a premise.
"""
import re

NAME = r'[A-Za-z_][A-Za-z_0-9]*'
TERM = r'\??[A-Za-z_][A-Za-z_0-9]*|[0-9]+'


def is_variable(term):
    return bool(re.fullmatch(r'[xyzuvw]\d*|\?[A-Za-z_][A-Za-z_0-9]*', term))


def parse_atom(text):
    match = re.fullmatch(rf'\s*({NAME})\s*\(([^()]*)\)\s*', text)
    if not match:
        raise ValueError('Expected a predicate such as Human(Socrates).')
    args = tuple(a.strip() for a in match[2].split(',')) if match[2].strip() else ()
    if any(not re.fullmatch(TERM, a) for a in args):
        raise ValueError('Only simple constants and variables are supported.')
    return match[1], args


def format_atom(atom):
    return f'{atom[0]}({", ".join(atom[1])})'


def parse_rule(text):
    parts = re.split(r'->|→', text)
    if len(parts) != 2:
        raise ValueError('Use premises -> conclusion.')
    premises = [parse_atom(p) for p in re.split(r'\s*(?:∧|&|\bAND\b)\s*', parts[0], flags=re.I)]
    conclusion = parse_atom(parts[1])
    bound = {a for _, args in premises for a in args if is_variable(a)}
    if any(is_variable(a) and a not in bound for a in conclusion[1]):
        raise ValueError('Every conclusion variable must appear in a premise.')
    return premises, conclusion


def unify(pattern, fact, substitution):
    """Match a possibly variable-containing predicate to a ground fact."""
    if pattern[0] != fact[0] or len(pattern[1]) != len(fact[1]):
        return None
    bindings = substitution.copy()
    for p, f in zip(pattern[1], fact[1]):
        if is_variable(p):
            if p in bindings and bindings[p] != f:
                return None
            bindings[p] = f
        elif p != f:
            return None
    return bindings


def apply_substitution(atom, substitution):
    return atom[0], tuple(substitution.get(a, a) for a in atom[1])


def find_matches(premises, known_facts):
    substitutions = [{}]
    for premise in premises:
        updated = []
        for theta in substitutions:
            for fact in known_facts:
                match = unify(premise, fact, theta)
                if match is not None and match not in updated:
                    updated.append(match)
        substitutions = updated
        if not substitutions:
            break
    return substitutions


def forward_chain(facts, rules, query):
    known = list(dict.fromkeys(facts))
    if any(is_variable(a) for _, args in known for a in args):
        raise ValueError('Initial facts must contain constants only.')
    known_set = set(known)
    derived = []
    if any(unify(query, fact, {}) is not None for fact in known):
        return True, derived, known
    while True:
        new_fact_added = False
        for premises, conclusion in rules:
            for theta in find_matches(premises, known):
                fact = apply_substitution(conclusion, theta)
                if fact not in known_set:
                    known.append(fact)
                    known_set.add(fact)
                    derived.append(fact)
                    new_fact_added = True
                    if unify(query, fact, {}) is not None:
                        return True, derived, known
        if not new_fact_added:
            return False, derived, known


def solve(facts, rules, query):
    return forward_chain([parse_atom(f) for f in facts],
                         [parse_rule(r) for r in rules], parse_atom(query))


def display(result):
    proved, derived, _ = result
    print('PROVED' if proved else 'NOT PROVED')
    if derived:
        for fact in derived:
            print('Derived fact:', format_atom(fact))
    elif proved:
        print('The query is already present in the initial knowledge base.')
    else:
        print('No new facts could be derived.')


TEST_CASES = [
    ('Query derived using one rule', ['Human(Socrates)'],
     ['Human(x) -> Mortal(x)'], 'Mortal(Socrates)', True,
     ['Mortal(Socrates)']),
    ('Query derived using two-step reasoning', ['Parent(John, Mary)'],
     ['Parent(x,y) -> Ancestor(x,y)'], 'Ancestor(John,Mary)', True,
     ['Ancestor(John,Mary)']),
    ('Query derived using recursive rule', ['Parent(John,Mary)', 'Parent(Mary,Alice)'],
     ['Parent(x,y) -> Ancestor(x,y)', 'Parent(x,y) AND Ancestor(y,z) -> Ancestor(x,z)'],
     'Ancestor(John,Alice)', True,
     ['Ancestor(John,Mary)', 'Ancestor(Mary,Alice)', 'Ancestor(John,Alice)']),
    ('Query already present as a fact', ['Student(Ravi)', 'Enrolled(Ravi)'],
     ['Student(x) -> Person(x)'], 'Student(Ravi)', True, []),
    ('Query cannot be derived', ['Human(Plato)'],
     ['Human(x) -> Mortal(x)'], 'Doctor(Plato)', False, ['Mortal(Plato)']),
]


def run_tests():
    passed = 0
    for i, (name, facts, rules, query, expected, expected_derived) in enumerate(TEST_CASES, 1):
        print(f'\nTest Case {i}: {name}')
        print('Facts:', '; '.join(facts))
        print('Rules:', '; '.join(rules))
        print('Query:', query)
        result = solve(facts, rules, query)
        display(result)
        ok = result[0] == expected and set(result[1]) == {parse_atom(f) for f in expected_derived}
        print('Test:', 'PASSED' if ok else 'FAILED')
        passed += ok
    print(f'\n{passed}/{len(TEST_CASES)} test cases passed.')
    return passed == len(TEST_CASES)


def main():
    print('First-Order Logic Forward Reasoning')
    print('1. Enter custom facts, rules and query')
    print('2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    if choice == '2':
        run_tests()
    elif choice == '1':
        try:
            facts = [f.strip() for f in input('Enter facts (separated by semicolons): ').split(';') if f.strip()]
            rules = [r.strip() for r in input('Enter rules (separated by semicolons): ').split(';') if r.strip()]
            query = input('Enter query: ')
            display(solve(facts, rules, query))
        except ValueError as e:
            print('Invalid input:', e)
    else:
        print('Invalid choice.')


if __name__ == '__main__':
    main()
