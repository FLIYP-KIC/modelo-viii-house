"""The Unreal mesh rules' name lists, read without Unreal (apply_mesh_rules.py imports unreal at its top)."""
import ast
from pathlib import Path

RULES = Path(__file__).resolve().parent / "unreal" / "apply_mesh_rules.py"
NO_NANITE = "NO_NANITE"


def no_nanite_meshes(path: Path = RULES) -> frozenset[str]:
    """The mesh asset names apply_mesh_rules.py draws without Nanite: its NO_NANITE set.

    The set must be written once, as a literal of strings at the file's top level, and never changed afterwards
    (no second assignment, no |=, no .add()): otherwise what this reads could differ from what Unreal gets, so it
    refuses instead of guessing.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    assigns = [node for node in tree.body if isinstance(node, ast.Assign) and len(node.targets) == 1
               and isinstance(node.targets[0], ast.Name) and node.targets[0].id == NO_NANITE]
    writes = [node for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id == NO_NANITE
              and not isinstance(node.ctx, ast.Load)]
    methods = [node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)
               and isinstance(node.value, ast.Name) and node.value.id == NO_NANITE]
    if len(assigns) != 1 or len(writes) != 1 or methods:
        raise ValueError(f"{path}: {NO_NANITE} must be one literal set at the top level, never changed afterwards "
                         f"(top-level assignments {len(assigns)}, writes {len(writes)}, methods used {methods})")
    names = ast.literal_eval(assigns[0].value)
    if not isinstance(names, set) or not all(isinstance(name, str) for name in names):
        raise ValueError(f"{path}: {NO_NANITE} must be a set of mesh asset names")
    return frozenset(names)
