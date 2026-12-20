# Changelog

All notable changes to **ComfyUI_YFG_Comical**. The version here is the pack
version in `pyproject.toml`, which is what the Comfy Registry and
ComfyUI-Manager show. Versions follow [Semantic Versioning](https://semver.org):

- **MAJOR** — breaks saved workflows (a node, input, or output removed or renamed)
- **MINOR** — a new node or feature
- **PATCH** — a bug fix only

Individual node files also carry their own `NODE_VERSION` for internal history.
Those are independent of the pack version and are noted in parentheses below.

## 1.16.0 — 2026-12-20

### Fixed
- **CivitAI MetaSave (V1 and V2):** metadata came back empty on current ComfyUI
  ("Positive prompt is empty", "Steps are empty"). ComfyUI now runs prompts
  through `PromptExecutor.execute_async()`, which the capture hook never saw.
  Both entry points are now hooked, and output lookups follow the new
  `get_cache()` / `CacheEntry` contract.
- **Random Prompt From File** *(node 1.5.0)*: restored features lost when an
  older copy of the file overwrote node 1.4.1 in pack 1.6.1:
  - `incremental` and `incremental_no_wrap` selection modes
  - console warnings when range bounds are clamped or inverted
  - localhost-only guard on the `/yfg/*` file-browser routes
- Kept the fix from that change: a separator line at the very top of a prompt
  file no longer drops the first prompt.
- Restored `piexif` to the dependencies; MetaSave needs it for JPEG and WebP.

### Changed
- The publish workflow refuses to publish a version that is not higher than
  every previous one, and tags each release `vX.Y.Z` automatically.

### Note on version numbers
Pack versions `1.6.1` and `1.6.2` were published by mistake after `1.15.1`.
The registry ranks them below 1.15.1, so they appeared as downgrades. They are
superseded by this release.

## 1.15.1 — 2026-08-17
- Power Lora Loader Extras: percentage option for strength nudges; copying
  trigger words pastes only the words.

## 1.15.0 — 2026-08-11
- Added **Text Concat Swap** node.

## 1.14.0 — 2026-08-01
- Added **CivitAI MetaSave V2**: dynamic extra metadata fields, metadata-aware
  filename tokens, configurable file numbering, `filename` / `filepath` outputs.
- Both save nodes moved to the `🐯 YFG/💾 Save` category.

## 1.13.0 — 2026-08-01
- Random Prompt From File: `range_start` and `range_end` outputs.

## 1.11.0 — 2026-07-31
- Random Prompt From File: `incremental` selection mode.

## 1.10.0 — 2026-07-23
- Power Lora Loader Extras: **Get Trigger Words** from rgthree's cached
  CivitAI info.

## 1.9.0 — 2026-07-21
- Added **Power Lora Loader Extras**: sort, bulk strength nudge and reset,
  randomize, drag-and-drop reorder.

## 1.8.0 — 2026-07-04
- Added **Live Preview Panel**: floating live sampler preview with global
  interrupt.

## 1.7.7 — 2026-07-02
- Security: `/yfg/*` filesystem endpoints restricted to localhost by default
  (opt in with `yfg_allow_remote.json`).

## 1.7.0 – 1.7.6 — 2026-06-05 to 2026-07-01
- Added **CivitAI MetaSave** (1.7.0), followed by compatibility fixes for
  ComfyUI's async output cache.

## 1.6.0 — 2026-05-26
- Added **Random Prompt From File** node.

## 1.5.0 — 2026-05-26
- Random Image From Directory enhancements.
