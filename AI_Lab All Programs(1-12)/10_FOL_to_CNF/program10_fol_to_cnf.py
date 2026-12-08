"""AI Lab Program 10: First-order logic to CNF (standard library only).
Quantifiers scope over the following formula up to a closing parenthesis.
Free variables, when present, are treated as implicitly universal.
"""
import re

TOKEN = re.compile(r'\s*(<->|->|[∀∃¬∧∨↔→~!&|(),.]|[A-Za-z_][A-Za-z_0-9]*|[0-9]+)')
ALIASES = {'forall':'∀', 'exists':'∃', 'not':'¬', 'and':'∧', 'or':'∨',
           'implies':'→', 'iff':'↔', '<->':'↔', '->':'→', '~':'¬', '!':'¬', '&':'∧', '|':'∨'}

class Parser:
    def __init__(self, source):
        self.tokens = []
        source = source.strip()
        while source:
            m = TOKEN.match(source)
            if not m:
                raise ValueError('Invalid input near ' + source)
            token = m.group(1)
            self.tokens.append(ALIASES.get(token.lower(), token))
            source = source[m.end():]
        self.i = 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def take(self, expected=None):
        token = self.peek()
        if token is None or (expected is not None and token != expected):
            raise ValueError('Expected ' + str(expected or 'expression'))
        self.i += 1
        return token

    def name(self):
        token = self.take()
        if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*|[0-9]+', token):
            raise ValueError('Expected a name')
        return token

    def term(self):
        name = self.name()
        args = []
        if self.peek() == '(':
            self.take()
            args.append(self.term())
            while self.peek() == ',':
                self.take()
                args.append(self.term())
            self.take(')')
        return (name, tuple(args))

    def unary(self):
        token = self.peek()
        if token == '¬':
            self.take()
            return ('¬', self.unary())
        if token in ('∀', '∃'):
            self.take()
            variable = self.name()
            if self.peek() == '.':
                self.take()
            return (token, variable, self.expression())
        if token == '(':
            self.take()
            result = self.expression()
            self.take(')')
            return result
        return ('atom', self.term())

    def expression(self, minimum=0):
        precedence = {'↔':1, '→':2, '∨':3, '∧':4}
        left = self.unary()
        while self.peek() in precedence and precedence[self.peek()] >= minimum:
            op = self.take()
            right = self.expression(precedence[op] + (0 if op == '→' else 1))
            left = (op, left, right)
        return left

    def parse(self):
        result = self.expression()
        if self.peek() is not None:
            raise ValueError('Unexpected token: ' + self.peek())
        return result


def eliminate(f):
    op = f[0]
    if op == 'atom':
        return f
    if op == '¬':
        return ('¬', eliminate(f[1]))
    if op in ('∀', '∃'):
        return (op, f[1], eliminate(f[2]))
    a, b = eliminate(f[1]), eliminate(f[2])
    if op == '→':
        return ('∨', ('¬', a), b)
    if op == '↔':
        return ('∧', ('∨', ('¬', a), b), ('∨', ('¬', b), a))
    return (op, a, b)


def nnf(f, neg=False):
    op = f[0]
    if op == 'atom':
        return ('¬', f) if neg else f
    if op == '¬':
        return nnf(f[1], not neg)
    if op in ('∀', '∃'):
        return (('∃' if op == '∀' else '∀') if neg else op, f[1], nnf(f[2], neg))
    return (('∨' if op == '∧' else '∧') if neg else op, nnf(f[1], neg), nnf(f[2], neg))


def term_names(t):
    return {t[0]}.union(*(term_names(a) for a in t[1]))


def names(f):
    if f[0] == 'atom':
        return term_names(f[1])
    if f[0] == '¬':
        return names(f[1])
    if f[0] in ('∀','∃'):
        return {f[1]} | names(f[2])
    return names(f[1]) | names(f[2])


def free_variables(f, bound=frozenset()):
    # The lab uses x, y, z, u, v, w for unquantified variables.
    def visit(t):
        if not t[1]:
            return {t[0]} if re.fullmatch(r'[xyzuvw][0-9]*', t[0]) and t[0] not in bound else set()
        return set().union(*(visit(a) for a in t[1]))
    if f[0] == 'atom':
        return set().union(*(visit(a) for a in f[1][1]))
    if f[0] == '¬':
        return free_variables(f[1], bound)
    if f[0] in ('∀','∃'):
        return free_variables(f[2], bound | {f[1]})
    return free_variables(f[1], bound) | free_variables(f[2], bound)


def replace_term(t, env):
    if not t[1]:
        return env.get(t[0], t)
    return (t[0], tuple(replace_term(a, env) for a in t[1]))


def replace_atom(atom, env):
    name, args = atom
    return (name, tuple(replace_term(a, env) for a in args))


def standardize(f, reserved, used, env=None):
    env = {} if env is None else env
    op = f[0]
    if op == 'atom':
        return ('atom', replace_atom(f[1], env))
    if op == '¬':
        return ('¬', standardize(f[1], reserved, used, env))
    if op in ('∀','∃'):
        old = new = f[1]
        if new in used:
            i = 1
            while old + str(i) in reserved:
                i += 1
            new = old + str(i)
            reserved.add(new)
        used.add(new)
        return (op, new, standardize(f[2], reserved, used, {**env, old:(new, ())}))
    return (op, standardize(f[1], reserved, used, env), standardize(f[2], reserved, used, env))


def prenex(f):
    op = f[0]
    if op in ('atom','¬'):
        return [], f
    if op in ('∀','∃'):
        q, body = prenex(f[2])
        return [(op, f[1])] + q, body
    q1, a = prenex(f[1])
    q2, b = prenex(f[2])
    return q1 + q2, (op, a, b)


def substitute(f, env):
    if f[0] == 'atom':
        return ('atom', replace_atom(f[1], env))
    if f[0] == '¬':
        return ('¬', substitute(f[1], env))
    return (f[0], substitute(f[1], env), substitute(f[2], env))


def skolemize(prefix, body, reserved, free):
    universals = sorted(free)
    env = {}
    for op, var in prefix:
        if op == '∀':
            universals.append(var)
        else:
            base = 'f' if universals else 'c'
            name, i = base, 1
            while name in reserved:
                name = base + str(i)
                i += 1
            reserved.add(name)
            env[var] = (name, tuple((v, ()) for v in universals))
    return substitute(body, env)


def clauses(f):
    if f[0] == '∧':
        return clauses(f[1]) + clauses(f[2])
    if f[0] == '∨':
        return [a + b for a in clauses(f[1]) for b in clauses(f[2])]
    return [[f]]


def simplify(cs):
    result = []
    seen = set()
    for clause in cs:
        unique = list(dict.fromkeys(clause))
        key = frozenset(unique)
        if any(('¬', lit) in key for lit in unique if lit[0] == 'atom'):
            continue
        if key not in seen:
            seen.add(key)
            result.append(unique)
    return result


def term_text(t):
    return t[0] + ('(' + ', '.join(map(term_text, t[1])) + ')' if t[1] else '')


def literal_text(f):
    return '¬' + literal_text(f[1]) if f[0] == '¬' else term_text(f[1])


def convert_to_cnf(source):
    f = nnf(eliminate(Parser(source).parse()))
    reserved = names(f)
    free = free_variables(f)
    f = standardize(f, reserved, set(free))
    prefix, body = prenex(f)
    cs = simplify(clauses(skolemize(prefix, body, reserved, free)))
    if not cs:
        return 'TRUE'
    texts = [' ∨ '.join(map(literal_text, c)) for c in cs]
    return ' ∧ '.join('(' + s + ')' if len(c) > 1 and len(cs) > 1 else s for c, s in zip(cs, texts))


TEST_CASES = [
    ('P(x) → Q(x)', '¬P(x) ∨ Q(x)'),
    ('¬(P(x) ∧ Q(x))', '¬P(x) ∨ ¬Q(x)'),
    ('∀x ∃y Loves(x, y)', 'Loves(x, f(x))'),
    ('∀x (P(x) → ∃y (Q(y) ∧ R(x, y)))', '(¬P(x) ∨ Q(f(x))) ∧ (¬P(x) ∨ R(x, f(x)))'),
    ('P(x) ↔ Q(x)', '(¬P(x) ∨ Q(x)) ∧ (¬Q(x) ∨ P(x))'),
]


def run_tests():
    passed = 0
    for i, (source, expected) in enumerate(TEST_CASES, 1):
        actual = convert_to_cnf(source)
        ok = actual == expected
        passed += ok
        print(f'\nTest Case {i}\nInput: {source}\nExpected: {expected}\nCNF: {actual}\nResult: {"PASS" if ok else "FAIL"}')
    print(f'\n{passed}/{len(TEST_CASES)} test cases passed.')
    return passed == len(TEST_CASES)


if __name__ == '__main__':
    print('First-Order Logic to CNF\n1. Enter a custom expression\n2. Run all lab test cases')
    choice = input('Enter choice: ').strip()
    if choice == '1':
        print('Use forall, exists, NOT, AND, OR, ->, <-> or Unicode symbols.')
        try:
            print('CNF:', convert_to_cnf(input('Enter FOL statement: ')))
        except ValueError as e:
            print('Invalid expression:', e)
    elif choice == '2':
        run_tests()
    else:
        print('Invalid choice.')
