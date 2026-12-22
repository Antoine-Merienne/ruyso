# 6. Forecast a series

You will split a series into trend and season, then extend it into the future.

**The question:** where is the CO2 in the air heading over the next two years?

![The finished pipeline](../../images/tutorials/6_forecast.png)

## 1. Prepare the dates

1. Add a Data Loader, `example_data`, with **dataset** set to `statsmodels/co2`: weekly readings, with gaps.
2. The dates are row labels here, not a column. Add a `reset_index` and set **index name** to `date`.
3. Add a `resample_datetime`. Set **datetime column** to `date`, **rule** to `MS`, **agg** to `mean` and **fill** to `interpolate_linear`. You get one value per month, with no gaps.
4. Add a `tail` with **n** set to `180`, to keep the last 15 years.

Forecasting needs evenly spaced dates without gaps. Most of the work is here.

## 2. See what it is made of

Add a Statistics node, `seasonal_decompose`. Set **column** to `co2` and **period** to `12`, because the pattern repeats every 12 months.

The Table tab shows three parts: a trend that climbs steadily, a season that goes up and down each year with the plants, and what is left over.

## 3. Forecast

Add a Statistics node, `arima`, wired to the `tail` node. Set:

| Setting | Value | Why |
|---|---|---|
| **column** | `co2` | what to forecast |
| **p**, **d**, **q** | 1, 1, 1 | a common starting point; `d` = 1 handles the trend |
| **seasonal** | on | there is a yearly pattern |
| **P**, **D**, **Q** | 0, 1, 1 | the same idea, for the season |
| **seasonal periods** | 12 | months in a year |
| **trend** | `n` | `d` and `D` already handle it |
| **forecast periods** | 24 | two years |

Not sure about p, d and q? Use [`auto_arima`](../../nodes/statistics.md#auto_arima), which tries combinations for you.

## 4. Draw it

Add a Grapher, `forecast_plot`, and wire the `model` output into it. Set **history window** to `72` to show only the last six years of the past.

## How to read it

The forecast continues the climb *and* the yearly wave. The first month is about 372.0, with a band from 371.5 to 372.6. The band widens with time, because errors add up.

A forecast assumes that the future behaves like the past. It cannot see a surprise coming.

## Try next

- Turn **seasonal** off. The yearly wave disappears.
- Test yourself: remove the last 24 months with [`head`](../../nodes/transform.md#head) (`n` = 156), forecast them, and compare with what really happened. With the season, the forecast is off by 0.4 on average; without it, by 1.7.

Finished file: [6_forecast.json](../../../examples/tutorials/6_forecast.json) · **Next:** [Draw a map](7-map.md)
