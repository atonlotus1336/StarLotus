"""Expression repairs derived from StarLotus contracts. Never execute generated Python."""
import ast
import operator
from itertools import product

# This order is shared by every arm. The notes are short paraphrases of repository behavior.
NOTES = {
    "budget": "Window budgeting reserves the reply first. A single optional item fits if its size is at most the space left after all required items and the reply.",
    "browse": "A memory record is visible when it is neither revoked nor superseded. An inferred record additionally needs permission to include inferred records.",
    "attempts": "Worker attempts count every started run. Count a run as unresolved until a worker_run result arrives, including when the result is a timeout.",
    "calls": "Unresolved calls in worker usage are claimed calls with neither a returned nor a failed handler event. Both outcomes close a claim.",
    "query": "Index search permits a query of up to 1024 characters with 1 through 32 distinct words. Its result limit must be 1 through 20 inclusive.",
    "config": "The native rollback copy supports existing host settings files up to 2000000 bytes. The more general file reader permits 4000000 bytes.",
    "path": "Index path lookup accepts an ordered list of 1 through 12 predicates. A start label, already stripped, must be nonempty and no longer than 512 characters.",
    "batch": "A session memory batch holds at most 100 records. Their combined encoded length must not exceed 1048576 bytes. Empty batches are permitted.",
    "review": "Worker usage needs review on an unresolved call, unresolved run, failed handler, worker error or timeout. Open grants alone do not trigger review.",
    "snapshot": "Index creation allows up to 100000 input records. Revoked and superseded rows still count toward this limit.",
    "benchmark": "The token planner benchmark accepts 1 through 100 repeats. The maximum item count is 4096.",
    "letter": "A text source is split into 2000 character passages. An indexed search excerpt shows at most the first 800 characters.",
}

# key, request, arguments, deliberately wrong expression, correct expression, test inputs
TASKS = [
    ("calls", "Fix the number of unresolved calls in worker usage.", "claimed returned failed",
     "claimed - returned", "claimed - returned - failed",
     [(0,0,0), (4,1,2), (5,2,3), (2,0,2), (7,3,0)]),
    ("query", "Repair index search validation for a query and result limit.", "length words limit",
     "words > 0 and limit <= 32", "length <= 1024 and 1 <= words <= 32 and 1 <= limit <= 20",
     list(product([10,1024,1025], [0,1,32,33], [0,1,20,21]))),
    ("budget", "Check if one optional item fits the window budget.", "window required reply size",
     "size < window - required", "size <= window - required - reply",
     [(100,50,20,x) for x in [0,29,30,31,49]] + [(30,20,10,0), (12,2,1,9), (20,20,1,0)]),
    ("browse", "Fix visibility for an inferred or revoked memory record.", "revoked superseded inferred include_inferred",
     "not revoked", "not revoked and not superseded and (not inferred or include_inferred)",
     list(product([False, True], repeat=4))),
    ("path", "Repair index path lookup bounds for a stripped start label and predicate list.", "label_length predicates",
     "label_length > 0 and predicates <= 3", "1 <= label_length <= 512 and 1 <= predicates <= 12",
     list(product([0,1,512,513], [0,1,3,12,13]))),
    ("config", "Check if existing settings are small enough for native rollback.", "size",
     "size <= 4000000", "size <= 2000000", [(x,) for x in [0,1,1999999,2000000,2000001,4000000]]),
    ("review", "Fix the worker usage needs review flag.", "unresolved_calls unresolved_runs failed errors timeouts open_grants",
     "failed or errors", "unresolved_calls or unresolved_runs or failed or errors or timeouts",
     list(product([False, True], repeat=6))),
    ("batch", "Check session memory batch record count and encoded size.", "count size",
     "count < 100", "count <= 100 and size <= 1048576",
     [(0,0)] + list(product([1,99,100,101], [1,1048575,1048576,1048577]))),
]

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Lt: operator.lt, ast.LtE: operator.le,
       ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Eq: operator.eq, ast.NotEq: operator.ne}


def evaluate(tree, values):
    """Only small integers and booleans, comparisons, addition, subtraction and logic."""
    def visit(node):
        if isinstance(node, ast.Name):
            return values[node.id]
        if isinstance(node, ast.Constant) and type(node.value) in (int, bool) and abs(node.value) <= 10**9:
            return node.value
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
            return OPS[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not visit(node.operand)
        if isinstance(node, ast.BoolOp):
            result = visit(node.values[0])
            for operand in node.values[1:]:
                if bool(result) == isinstance(node.op, ast.And):
                    result = visit(operand)
            return result
        if isinstance(node, ast.Compare):
            left = visit(node.left)
            for op, right in zip(node.ops, node.comparators):
                value = visit(right)
                if not OPS[type(op)](left, value):
                    return False
                left = value
            return True
        raise ValueError("outside the expression language")
    return visit(tree)


def score(task, answer):
    _, _, names, _, correct, cases = task
    reference = ast.parse(correct, mode="eval").body
    try:
        if not isinstance(answer, str) or len(answer) > 512:
            raise ValueError
        tree = ast.parse(answer.strip(), mode="eval").body
        allowed = (ast.Name, ast.Load, ast.Constant, ast.BinOp, ast.UnaryOp, ast.BoolOp,
                   ast.Compare, ast.And, ast.Or, ast.Not, *OPS)
        for node in ast.walk(tree):
            if not isinstance(node, allowed) or isinstance(node, ast.Name) and node.id not in names.split():
                raise ValueError
        for case in cases:
            values = dict(zip(names.split(), case, strict=True))
            actual, expected = evaluate(tree, values), evaluate(reference, values)
            if type(actual) != type(expected) or actual != expected:
                return "wrong"
    except (ValueError, SyntaxError, TypeError, KeyError, RecursionError):
        return "invalid"
    return "pass"
