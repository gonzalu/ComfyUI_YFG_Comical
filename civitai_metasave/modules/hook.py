# =============================================================================
# Author      : Manny Gonzalez (YFG)
# Title       : YFG CivitAI MetaSave - Execution Hook
# Nickname    : YFG_CivitAI_MetaSave
# Description : Monkey-patches ComfyUI's prompt executor and get_input_data()
#               to capture the live prompt, extra data, executor reference, and
#               current save-node ID at generation time, making them available
#               to the metadata capture pipeline.
#
#               ComfyUI moved execution to an async path: main.py now awaits
#               PromptExecutor.execute_async() directly, and the synchronous
#               execute() survives only as a legacy wrapper nothing calls. Both
#               are hooked here so the capture works on old and new releases.
# =============================================================================

# Global state populated by the hooks at execution time
current_prompt             = {}
current_extra_data         = {}
prompt_executer            = None
current_save_image_node_id = -1

# Save-node classes to watch for. Populated by civitai_metasave/__init__.py.
# A set rather than a single class so that V1 and V2 (and any future version)
# can share this one set of monkey-patches.
_SaveNodeClasses = set()

# Backwards-compatible alias; assigning to it still works.
_SaveNodeClass = None

# The unpatched execution.get_input_data, stashed by modules/__init__.py so the
# capture pass can call it without re-triggering pre_get_input_data for every
# node in the graph.
original_get_input_data = None


def pre_execute(self, prompt=None, prompt_id=None, extra_data=None,
                execute_outputs=None, *args, **kwargs):
    """
    Runs before the executor starts a prompt.

    Signature is deliberately permissive: ComfyUI has changed the positional
    arguments of the execute entry points more than once, and a TypeError here
    would break generation itself, not just the metadata.
    """
    global current_prompt, current_extra_data, prompt_executer
    if prompt is not None:
        current_prompt = prompt
    if extra_data is not None:
        current_extra_data = extra_data
    prompt_executer = self


def pre_get_input_data(inputs, class_def, unique_id, *args, **kwargs):
    global current_save_image_node_id
    if class_def in _SaveNodeClasses:
        current_save_image_node_id = unique_id
    elif _SaveNodeClass is not None and class_def == _SaveNodeClass:
        current_save_image_node_id = unique_id
