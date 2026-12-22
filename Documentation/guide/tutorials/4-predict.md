# 4. Predict a category

You will train a model, then judge it on rows it has never seen.

**The question:** can a few measurements tell a male penguin from a female one?

![The finished pipeline](../../images/tutorials/4_predict.png)

## 1. Prepare the table

1. Add a Data Loader, `example_data`, with **dataset** set to `seaborn/penguins`.
2. Add a `column_filter` and keep `sex`, `bill_length_mm`, `bill_depth_mm`, `flipper_length_mm` and `body_mass_g`.
3. Add a `drop_na` with the same five columns. 333 penguins remain.

## 2. Set some rows aside

Judging a model on the rows it learnt from is like giving a pupil the exam answers beforehand. So split the table first.

Add a Transformer, `train_test_split`. Set **target column** to `sex`, **test size** to `0.25`, and turn on **stratify** to keep the same share of males and females on both sides.

The node has four outputs. `X` is the measurements, `y` is the answer, and each comes in a `train` and a `test` part.

## 3. Train

Add a Model, `random_forest_fit`. Wire `X_train` to `X_train` and `y_train` to `y_train`. The default settings are fine.

## 4. Judge

Add three nodes and wire them like this:

| Node | `model` | `X` | `y` |
|---|---|---|---|
| Model, `model_scores` | from the forest | from `X_test` | from `y_test` |
| Grapher, `confusion_matrix_plot` | from the forest | from `X_test` | from `y_test` |
| Model, `model_coeffs` | from the forest | | |

In `model_scores`, tick `accuracy`, `balanced_accuracy` and `roc_auc`.

## How to read it

- **Accuracy is about 0.88.** The model is right for 88 of every 100 penguins it has never seen. Guessing would give about 50.
- **The confusion matrix** shows which mistakes it makes: rows are the truth, columns the prediction.
- **The importance table** says what it relied on: bill depth (0.36) and body mass (0.35) count most, flipper length (0.10) least.

## Try next

- Replace the forest with [`logistic_regression_fit`](../../nodes/model.md#logistic_regression_fit). A simpler model that does as well is the better choice.
- With only 84 test rows, a few penguins can shift the score. Change **random state** in the split a few times: accuracy moves between about 0.88 and 0.94. Never trust a single decimal.

Finished file: [4_predict.json](../../../examples/tutorials/4_predict.json) · **Next:** [Find hidden groups](5-find-groups.md)
