# Changelog

## v0.2.1-alpha

Maintenance update on top of the [v0.2.0-alpha snapshot](https://github.com/hlu907456-byte/CSD/tree/5dfc63c04f9028ef64b687cdf86efe9bada6f1ea), preserved on [archive/v0.2.0-alpha](https://github.com/hlu907456-byte/CSD/tree/archive/v0.2.0-alpha). See the [follow-up audit](docs/audit-v0.2.1.md).

- Check continuity between shots within one request, optional voice and lip-sync consistency, and explicit per-request limits. Retain the one-request default through 30 seconds. Accept 〇 in spoken years and warn about fast or potentially incomplete readings.
- Show an initial part of a viewing packet after validating the full input. Add an [order-balanced text comparison](skills/csd-director/references/evaluation.md) and record a [pilot with an earlier candidate](experiments/dumplings.md), including the preference for the baseline.
- Emit UTF-8 diagnostics for both review commands when the host uses a legacy pipe encoding such as GBK.
- Connect the [quick start](docs/00_Quick_Start.md), [principles and history](docs/README.md), [worked cases](examples/README.md), [review sheet](templates/concept-review.md) and [chat prompt](prompt/system_prompt.md). The newly written principles 01–04 are explicitly marked as such. Historical drafts keep their paths and contents.

## v0.2.0-alpha

Snapshot of CSD and CSD Director. The version label tracks this repository. Historical drafts keep their own numbering.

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
