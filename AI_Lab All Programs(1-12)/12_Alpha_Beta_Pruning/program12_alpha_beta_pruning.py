"""AI Lab Program 12: Alpha-Beta Pruning (Python 3, standard library only).

Represent a game tree with nested lists and integer leaf scores.
The root is MAX by default; MAX and MIN alternate at successive levels.
Run this file and select option 2 for the built-in lab-style tests.
"""

import ast
from math import inf


def validate_tree(tree):
    """Require integer scores and nonempty internal nodes."""
    if type(tree) is int:
        return
    if not isinstance(tree, (list, tuple)) or not tree:
        raise ValueError("Use integer leaves and nonempty nested lists.")
    for child in tree:
        validate_tree(child)


def leaf_count(tree):
    if type(tree) is int:
        return 1
    return sum(leaf_count(child) for child in tree)


def minimax(tree, maximizing=True):
    """Return the optimal score and number of leaf evaluations."""
    if type(tree) is int:
        return tree, 1
    scores = [minimax(child, not maximizing) for child in tree]
    choose = max if maximizing else min
    return choose(score for score, _ in scores), sum(n for _, n in scores)


def alpha_beta(tree, alpha=-inf, beta=inf, maximizing=True, stats=None):
    """Return the optimal score, updating search statistics in place."""
    if stats is None:
        stats = {"evaluated": 0, "pruned": 0,
                 "alpha_cutoffs": 0, "beta_cutoffs": 0}

    if type(tree) is int:
        stats["evaluated"] += 1
        return tree

    best = -inf if maximizing else inf
    for i, child in enumerate(tree):
        score = alpha_beta(child, alpha, beta, not maximizing, stats)
        if maximizing:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)

        if alpha >= beta and i + 1 < len(tree):
            # Count only branches actually skipped, not mere bound crossings.
            stats["pruned"] += sum(leaf_count(t) for t in tree[i + 1:])
            key = "beta_cutoffs" if maximizing else "alpha_cutoffs"
            stats[key] += 1
            break

    return best


def solve(tree, maximizing=True):
    validate_tree(tree)
    stats = {"evaluated": 0, "pruned": 0,
             "alpha_cutoffs": 0, "beta_cutoffs": 0}
    score = alpha_beta(tree, maximizing=maximizing, stats=stats)
    plain_score, plain_count = minimax(tree, maximizing)
    return score, plain_score, plain_count, stats


def display_result(tree, maximizing=True):
    score, plain_score, plain_count, stats = solve(tree, maximizing)
    print("Game tree:", tree)
    print("Root player:", "MAX" if maximizing else "MIN")
    print("Optimal value:", score)
    print("Minimax value:", plain_score)
    print("Leaves evaluated by Minimax:", plain_count)
    print("Leaves evaluated by Alpha-Beta:", stats["evaluated"])
    print("Leaves pruned:", stats["pruned"])
    print("Alpha cutoffs (at MIN nodes):", stats["alpha_cutoffs"])
    print("Beta cutoffs (at MAX nodes):", stats["beta_cutoffs"])
    return score, plain_score, plain_count, stats


# These are original lab-style test cases, not official faculty test cases.
# Fields: name, tree, MAX root?, expected score, evaluated leaves,
# expected alpha cutoffs, expected beta cutoffs.
TEST_CASES = [
    ("Normal game tree", [[3, 5], [6, 9]], True, 6, 4, 0, 0),
    ("Alpha cutoff at MIN node", [[5, 6], [2, 9]], True, 5, 3, 1, 0),
    ("Beta cutoff at MAX node", [[2, 3], [5, 9]], False, 3, 3, 0, 1),
    ("No pruning", [[1, 2], [3, 4]], True, 3, 4, 0, 0),
    ("Negative leaf values", [[-5, -2], [-8, -1]], True, -5, 3, 1, 0),
    ("Deeper binary tree", [[[3, 5], [6, 9]], [[1, 2], [0, -1]]],
     True, 5, 5, 1, 1),
    ("Equal scores (alpha equals beta)", [[4, 4], [4, 4]], True, 4, 3, 1, 0),
    ("Single terminal node", 7, True, 7, 1, 0, 0),
    ("Uneven tree depth", [2, [4, [1, 6]]], True, 4, 4, 0, 0),
]


def run_tests():
    passed = 0
    for i, case in enumerate(TEST_CASES, 1):
        name, tree, maximizing, expected, evaluated, a_cuts, b_cuts = case
        print(f"\nTest Case {i}: {name}")
        score, plain_score, plain_count, stats = display_result(tree, maximizing)
        ok = (score == plain_score == expected
              and stats["evaluated"] == evaluated
              and stats["pruned"] == plain_count - evaluated
              and stats["alpha_cutoffs"] == a_cuts
              and stats["beta_cutoffs"] == b_cuts)
        print("Expected optimal value:", expected)
        print("Result:", "PASS" if ok else "FAIL")
        passed += ok
    print(f"\n{passed}/{len(TEST_CASES)} test cases passed.")
    return passed == len(TEST_CASES)


def main():
    print("Alpha-Beta Pruning Algorithm")
    print("1. Enter a custom game tree")
    print("2. Run all test cases")
    choice = input("Enter choice: ").strip()
    if choice == "1":
        try:
            print("Example tree: [[5, 6], [2, 9]]")
            tree = ast.literal_eval(input("Enter game tree: "))
            player = input("Root player (MAX/MIN, default MAX): ").strip().upper()
            if player not in ("", "MAX", "MIN"):
                raise ValueError("Root player must be MAX or MIN.")
            display_result(tree, player != "MIN")
        except (ValueError, SyntaxError, RecursionError) as error:
            print("Invalid input:", error)
    elif choice == "2":
        run_tests()
    else:
        print("Invalid choice.")


if __name__ == "__main__":
    main()
