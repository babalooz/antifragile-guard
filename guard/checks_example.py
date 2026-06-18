"""
Example checks — copy this to `checks.py` next to guard.py and adapt.

Each remembered bug should have a matching @check here. Keep checks fast and
deterministic; they run on every commit. Raise GuardFailure(msg) to block.
"""
import pathlib
import re

from guard import check, GuardFailure


@check(name="valid_status_values")
def _valid_status_values():
    """BUG-001: a status string drifted from the allowed set.

    Generalize the bug instance into its CLASS: any status literal must belong
    to the allowed set. This catches the next typo too, not just the one you hit.
    """
    allowed = {"pending", "active", "completed", "failed"}
    root = pathlib.Path("app")
    if not root.exists():
        return
    for f in root.rglob("*.py"):
        text = f.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"""status\s*=\s*["'](\w+)["']""", text):
            if m.group(1) not in allowed:
                raise GuardFailure(f"{f}: status='{m.group(1)}' not in {sorted(allowed)}")


_GUARD_DIR = pathlib.Path(__file__).resolve().parent


@check(name="no_unresolved_blockers")
def _no_unresolved_blockers():
    """Optional hygiene: block committing a hard blocker marker.

    Lighter than a linter — just the marker you decided is commit-blocking. Note
    the two disciplines from references/antifragile-patterns.md applied here:
      • skip the guard's OWN directory, so the check never matches its own source
        (a check that flags itself is the classic self-trigger footgun);
      • build the marker from parts so this line isn't a literal match either.
    """
    marker = "BLOCK" + "ER:"
    for f in pathlib.Path(".").rglob("*.py"):
        rf = f.resolve()
        # immediate-parent only (see checks_library): never exclude a whole subtree
        if rf.parent == _GUARD_DIR:
            continue
        if "site-packages" in str(f):
            continue
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if marker in line:
                raise GuardFailure(f"{f}:{i} contains a blocker marker")
