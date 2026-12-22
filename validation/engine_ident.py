"""Record the engine that actually ran, read from the imported modules themselves.

HELD (never publish). Used by engine_check.py and triage_check.py.

For each module (yukti, the engine; ailab, the adapter) this resolves the directory the
module was imported from, finds the git checkout that contains it, and records that
checkout's HEAD commit, tree, any tag pointing at HEAD, and its path. It raises
EngineIdentityError, and the caller exits non-zero, if the module is not inside a git
checkout or if that checkout has any uncommitted or untracked change. A run that cannot
name the exact committed code it ran produces no result.

Where the adapter comes from: AILAB_ROOT (environment), else the private checkout path.
The engine comes from normal import resolution, so PYTHONPATH=<clone>/src selects it.
"""
import os
import subprocess
import sys
from pathlib import Path

AILAB_ROOT = os.environ.get("AILAB_ROOT", "/Users/jitendranjoshi/code/ai-security-lab")


class EngineIdentityError(RuntimeError):
    pass


def _git(cwd, *args):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise EngineIdentityError("git %s failed in %s: %s" % (" ".join(args), cwd, r.stderr.strip()))
    return r.stdout.strip()


def checkout_identity(module):
    """Identity of the git checkout that holds an imported module. Fails loudly."""
    mod_dir = Path(module.__file__).resolve().parent
    try:
        top = _git(mod_dir, "rev-parse", "--show-toplevel")
    except EngineIdentityError:
        raise EngineIdentityError("%s imported from %s, which is not inside a git checkout"
                                  % (module.__name__, mod_dir))
    # Any change at all, tracked or untracked, means HEAD does not name the code that ran.
    # .gitignored files (bytecode caches, venvs) are not code under review and are skipped.
    r = subprocess.run(["git", "-C", top, "status", "--porcelain", "--untracked-files=all"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise EngineIdentityError("git status failed in %s: %s" % (top, r.stderr.strip()))
    dirty = r.stdout.rstrip()
    if dirty:
        raise EngineIdentityError("%s checkout %s is dirty, refusing to run:\n%s"
                                  % (module.__name__, top, dirty))
    tags = _git(top, "tag", "--points-at", "HEAD").split()
    return {"module_dir": str(mod_dir), "checkout": top,
            "head": _git(top, "rev-parse", "HEAD"),
            "tree": _git(top, "rev-parse", "HEAD^{tree}"),
            "tags_at_head": tags}


def engine_identity(pin=None):
    """Import the adapter and engine, then identify both from where they were loaded."""
    if AILAB_ROOT not in sys.path:
        sys.path.insert(0, AILAB_ROOT)
    import ailab.govern  # noqa: F401  (the adapter path the checks call)
    import yukti
    ailab = sys.modules["ailab"]
    try:
        y = checkout_identity(yukti)
        lab = checkout_identity(ailab)
    except EngineIdentityError as e:
        sys.exit("ENGINE IDENTITY CHECK FAILED: %s" % e)
    ident = {"yukti_version": getattr(yukti, "__version__", "unknown"),
             "yukti_head": y["head"], "yukti_tree": y["tree"], "yukti_tags": y["tags_at_head"],
             "yukti_checkout": y["checkout"],
             "lab_head": lab["head"], "lab_tree": lab["tree"], "lab_tags": lab["tags_at_head"],
             "lab_checkout": lab["checkout"]}
    if pin is not None:
        ident["engine_pin"] = pin
        ident["pinned_run"] = ident["yukti_version"] == pin
    return ident


def describe(ident):
    def tag(ts):
        return " [%s]" % ",".join(ts) if ts else ""
    return "engine: yukti %s @ %s%s (%s); lab @ %s%s (%s)" % (
        ident["yukti_version"], ident["yukti_head"][:12], tag(ident["yukti_tags"]), ident["yukti_checkout"],
        ident["lab_head"][:12], tag(ident["lab_tags"]), ident["lab_checkout"])
