# =============================================================================
# Author      : Manny Gonzalez (YFG)
# Title       : YFG CivitAI MetaSave - Modules Package Init
# Nickname    : YFG_CivitAI_MetaSave
# Description : Installs the pre-execution hooks by monkey-patching ComfyUI's
#               prompt executor and get_input_data() so the metadata capture
#               pipeline can observe the live graph.
#
#               ComfyUI's server now awaits PromptExecutor.execute_async()
#               directly; the synchronous execute() is a legacy wrapper that
#               nothing on the server path calls. Patching only execute() means
#               the hooks never fire, the captured prompt stays empty, and
#               every metadata field comes back blank. Both entry points are
#               patched here, and each patch is applied at most once.
# =============================================================================

import functools
import inspect

import execution

from . import hook
from .hook import pre_execute, pre_get_input_data

# Marker attribute so re-importing this module never double-wraps a function
_PATCH_FLAG = "_yfg_metasave_patched"


def prefix_function(function, prefunction):
    """Wrap a synchronous *function* so that *prefunction* always runs first."""
    @functools.wraps(function)
    def run(*args, **kwargs):
        try:
            prefunction(*args, **kwargs)
        except Exception:
            # Never let metadata capture break generation
            pass
        return function(*args, **kwargs)
    setattr(run, _PATCH_FLAG, True)
    return run


def prefix_async_function(function, prefunction):
    """
    Wrap a coroutine *function* so that *prefunction* runs first.

    A synchronous wrapper cannot be used here: it would return the coroutine
    without awaiting it, and the caller would await the wrapper's return value
    instead of the real execution.
    """
    @functools.wraps(function)
    async def run(*args, **kwargs):
        try:
            prefunction(*args, **kwargs)
        except Exception:
            pass
        return await function(*args, **kwargs)
    setattr(run, _PATCH_FLAG, True)
    return run


def _already_patched(obj):
    return getattr(obj, _PATCH_FLAG, False)


# --- Executor entry points -------------------------------------------------
# execute_async is the live path on current ComfyUI; execute is the legacy
# synchronous one. Patch whichever exist. If both run (older builds route
# execute -> execute_async) the pre-hook simply records the same state twice.

_target = getattr(execution.PromptExecutor, "execute_async", None)
if _target is not None and not _already_patched(_target):
    if inspect.iscoroutinefunction(_target):
        execution.PromptExecutor.execute_async = prefix_async_function(_target, pre_execute)
    else:
        execution.PromptExecutor.execute_async = prefix_function(_target, pre_execute)

_target = getattr(execution.PromptExecutor, "execute", None)
if _target is not None and not _already_patched(_target):
    if inspect.iscoroutinefunction(_target):
        execution.PromptExecutor.execute = prefix_async_function(_target, pre_execute)
    else:
        execution.PromptExecutor.execute = prefix_function(_target, pre_execute)


# --- get_input_data --------------------------------------------------------
# Keep a reference to the unpatched function so the capture pass can call it
# without re-firing pre_get_input_data for every node it walks.

if hook.original_get_input_data is None:
    hook.original_get_input_data = execution.get_input_data

if not _already_patched(execution.get_input_data):
    execution.get_input_data = prefix_function(execution.get_input_data, pre_get_input_data)
