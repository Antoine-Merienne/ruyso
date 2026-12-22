# The Structural Model tab

Write your own equations here, for the [structural model nodes](../nodes/model.md#writing-your-own-equations). New to this? Start with [the tutorial](../guide/tutorials/8-structural-model.md).

![The Structural Model tab](../images/screens/structural.png)

The tab appears when you add a `structural_model` node, and goes away when you delete the last one.

| Part | What it does |
|---|---|
| **Model** | chooses which equations you are editing, if you have several such nodes |
| **Editor** (left) | one equation per line |
| **Line at the bottom** | counts your equations, or tells you what is wrong and on which line |
| **Preview** (top right) | your equations, written as maths |
| **Symbols** (bottom right) | every name you used, and the equations it appears in |

## Write an equation

```
log(food) = a + b*log(income) + e
```

- **End with an error term**, named `e`, `e1`, `e_x`, `eps…` or `u…`. Add it; never multiply by it.
- **Powers:** `x^2`. **Functions:** `exp`, `log`, `sqrt`, `abs`, `sin`, `cos`, `tanh`.
- **The past:** `lag(x, 1)` is the previous value of `x`.
- **Comments:** anything after `#` is ignored.

You do not say here which names are columns and which are unknowns. You do that next, in the [`structural_map`](../nodes/model.md#structural_map) node.

Your text is saved with the pipeline, and **Edit ▸ Undo** works on it.
