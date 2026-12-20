# The Structural Model tab

The Structural Model tab is where a `structural_model` node's equations
are written ([node reference](../nodes/model.md#structural-models)).

It appears in the tab band as soon as the canvas holds a
`structural_model` node, and goes away when the last one is deleted.
Creating the node switches to the tab; opening a pipeline that contains
one does not.

- **Model**: which `structural_model` node is being edited, when there
  are several.
- **Editor**: one equation per line. Text is written to the node after a
  short pause in typing, or when the editor loses focus. It is an
  ordinary node parameter, so it is saved with the pipeline and Edit ▸
  Undo reverts it. The node's `equations` box in the Options panel
  edits the same text.
- **Status line**: the equation and symbol counts, or the first problem
  found with its line number (e.g. "line 2: the error term e must be
  added, not multiplied…").
- **Preview**: the equations typeset as maths, lags written `x_{t-1}`.
- **Symbols**: every name, the equations it appears in, and whether it
  is lagged or an error term. Whether a symbol is data or a parameter is
  decided in the `structural_map` node.
