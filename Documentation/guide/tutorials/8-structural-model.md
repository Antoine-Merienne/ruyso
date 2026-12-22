# 8. Write your own model

When you already have a theory, you can write it as an equation and let the data fill in the numbers. This is the most advanced tutorial; the others do not depend on it.

**The question:** when a household earns 10% more, how much more does it spend on food?

![The finished pipeline](../../images/tutorials/8_structural_model.png)

## The equation

```
log(food) = a + b*log(income) + e
```

- `food` and `income` are in the data.
- `a` and `b` are the unknown numbers to find.
- `e` is the error: everything the equation leaves out.

Why `log`? With logs on both sides, `b` reads as a percentage: if income rises by 1%, food spending rises by about `b`%.

## 1. Load the data

Add a Data Loader, `example_data`, with **dataset** set to `statsmodels/engel`: 235 Belgian households in the 19th century.

## 2. Write the equation

Add a Model, `structural_model`. A new tab, [Structural Model](../../panels/structural.md), opens. Type the equation there. Ruyso displays it as maths and tells you if something is wrong.

## 3. Say what is what

Add a Model, `structural_map`, and wire in both the data and the equation. For each name in the equation, choose the column it stands for:

- `food` is `foodexp`
- `income` is `income`

Leave `a` and `b` without a column: they are what you are looking for.

## 4. Estimate

Add a Model, `structural_estimate`. Wire in the data, and the `model` from `structural_map`. Keep **method** on `mle`.

To present the result, wire `params` into a Grapher, `table_viewer`, with **style** set to `three_line`.

## How to read it

`b` is about **0.86**, with a confidence interval from 0.82 to 0.90. A household earning 10% more spends about 8.6% more on food.

The whole interval is below 1, so food takes a *smaller share* of the budget as income grows. Ernst Engel noticed this in 1857, and it is now called Engel's law.

## Try next

- Remove both `log`s. What does `b` mean now?
- Read about [priors and the other estimation methods](../../nodes/model.md#writing-your-own-equations).

Finished file: [8_structural_model.json](../../../examples/tutorials/8_structural_model.json)
