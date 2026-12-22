# Glossary

Statistics and machine learning words, in plain English.

| Word | Meaning |
|---|---|
| **Accuracy** | The share of predictions that are right. Misleading when one category is rare: if 1% of payments are fraud, always answering "no" is 99% accurate. |
| **AUC** | How well a model ranks two categories. 0.5 is guessing, 1 is perfect. |
| **Categorical** | A column of labels, such as a country or a colour. |
| **Classification** | Predicting a category. |
| **Cluster** | A group of rows that look alike, found without being told what to look for. |
| **Coefficient** | How much the result changes when one column goes up by one, the others staying put. |
| **Colormap** | A set of colours used by a chart. |
| **Confidence interval** | The range where the true value plausibly lies. Narrow means precise. |
| **Correlation** | How closely two numbers move together, from -1 (opposite) to 1 (together). 0 means no straight-line link. It does not say that one causes the other. |
| **CRS** | The system that turns coordinates into places on a map. Latitude and longitude are `EPSG:4326`. |
| **Distribution** | How the values of a column are spread out. |
| **Feature** | A column the model uses to predict. |
| **Fit** | Let a model learn from data. |
| **Index** | The row labels on the left of a table. |
| **Mean, median** | The mean is the average. The median is the middle value, which a few extreme values barely move. |
| **Missing value** | An empty cell. |
| **Normal distribution** | The bell curve: most values near the middle, few at the ends. |
| **Outlier** | A value far from the others. It may be a mistake, or the most interesting row. |
| **Overfitting** | When a model memorises its training rows and then does badly on new ones. |
| **p-value** | How surprising your data would be if there were no real difference. Small (often below 0.05) suggests a real one. It says nothing about how *big* the difference is. |
| **Parameter** | A number the model learns from the data. |
| **R²** | The share of the ups and downs a model explains. 1 is all of it, 0 no better than the average. |
| **Random state** | A number that makes random choices repeatable. Keep it, and you get the same result every time. |
| **Regression** | Predicting a number, or measuring how it changes with others. |
| **Residual** | What the model got wrong: the real value minus the predicted one. |
| **Seasonality** | A pattern that repeats at a fixed interval, such as every year. |
| **Standard deviation** | The typical distance from the average. |
| **Standardise** | Put columns on the same scale, so that grams do not outweigh kilometres. |
| **Target** | The column you want to predict. |
| **Training and test rows** | The model learns on the first and is judged on the second, which it has never seen. |
| **Trend** | The long-term direction of a series. |
