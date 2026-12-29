# Changelog

## v0.2.0-alpha

Working version of CSD and CSD Director. The version label tracks this repository. Historical drafts keep their own numbering.

### Added

- [Premise checks and small story prototypes](skills/csd-director/references/development.md) with separate judgments of conceptual clarity and dramatic potential.
- [Blind viewing and independent review](skills/csd-director/references/review.md), a local picture-and-sound packet command and [paired evaluations with ablations](skills/csd-director/references/evaluation.md).
- Optional voice kinds, generation-unit handoffs, reference locks, edit scope and non-blocking repeated dialogue warnings in the [timing checker](skills/csd-director/scripts/check_timing.py). Existing timeline input remains supported.
- [Runnable examples](examples/README.md), [templates](templates/README.md), [workflow routes](workflows/README.md), [isolated text trials](experiments/README.md) and [regression tests](tests/). The trial has no real audience or rendered video.

### Fixed

- Reject duplicate JSON keys, invalid text, missing picture coverage and single requests just over 30 seconds. Preserve very small timing shortfalls and handle decimal boundaries.
- Allow root-level test discovery. Check skill references, the standalone folder, archived inputs and the version shown in the README.
- Clarify the scope of historical story heuristics and multi-person style references. See the [documentation index](docs/README.md).

## v0.1.0-alpha

### Director baseline

The following additions were listed under “Unreleased” at [b68ba6c](https://github.com/hlu907456-byte/CSD/commit/b68ba6c31ccdb00b3ce1aabc5c03853614274483). The existing [archive/v0.1.0-alpha](https://github.com/hlu907456-byte/CSD/tree/archive/v0.1.0-alpha) points to that snapshot. This records the historical status without creating a release or moving the archive.

- CSD Director v0.1.0-alpha, a Chinese-language skill for concept development, shot planning and video prompts.
- A library of 50 performance cues, three example prompts and a single-request default for clips up to 30 seconds.
- A Python timing checker and 20 regression tests for dialogue, silence, picture continuity and generation boundaries.

### Initial repository

- Initial repository
- Project philosophy
- Repository structure
