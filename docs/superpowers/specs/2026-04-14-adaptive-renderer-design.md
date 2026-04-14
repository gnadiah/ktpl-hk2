# Adaptive Renderer Design

**Context**

The quiz app currently renders cleanly on medium-width terminals, but long prompts, long answers, and long multiple-choice options become hard to read on narrow terminals because the header, footer, padding, and panel widths compete for limited vertical space. The app should keep the fast "one-screen" study flow while adapting more gracefully to constrained terminal sizes.

**Goals**

- Keep the current one-screen study experience for normal terminals.
- Improve readability for long prompts, answers, and choices on narrow terminals.
- Reduce layout duplication in the render layer.
- Preserve existing quiz behavior outside of presentation.
- Update the project workflow to use `uv` for dependency installation and execution.

**Non-Goals**

- Replacing Rich with another UI framework.
- Introducing interactive scrolling, paging, or new quiz modes.
- Changing parsing, scoring, or progress-tracking behavior.

**Design**

The renderer will move to an adaptive layout model driven by terminal width and height. Instead of hard-coded panel widths and repeated scene construction, the render module will derive a compactness profile from the current console size and use shared helpers to build headers, content panels, and control footers.

For narrow terminals, the header will automatically collapse to fewer lines and shorter labels, while content panels will reduce side padding to free more width for actual study text. Multiple-choice options will render with hanging indentation so wrapped lines stay aligned beneath the choice label. Control hints will also support compact wording.

The implementation will favor preserving the question body over metadata. This means layout helpers should spend less space on decorative framing and more on readable content when width or height is constrained.

**Testing**

Add rendering tests that cover:

- Long MCQ content on narrow terminals.
- Long short-answer prompt/answer pairs on narrow terminals.
- Compact header behavior on narrow terminals.
- Regression coverage for the home menu duplication bug.

**Docs / Tooling**

Document `uv sync` and `uv run ...` usage in the README and validate the environment with `uv`.
