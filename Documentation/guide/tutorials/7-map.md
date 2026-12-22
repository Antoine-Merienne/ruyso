# 7. Draw a map

Any table with a latitude and a longitude can become a map.

**The question:** where are France's largest cities?

![The finished pipeline](../../images/tutorials/7_map.png)

## Before you start

Download [cities.csv](../../../examples/tutorials/cities.csv): open the link, then click the download button above the table. The populations are rounded.

## 1. Load the cities

Add a Data Loader, `csv_loader`, click **Browse…** and pick the file. The columns include `longitude`, `latitude` and `population_thousands`.

## 2. Turn coordinates into places

To Ruyso, those two columns are still plain numbers. Add a Transformer, `dataframe_to_geo`. Keep **source** on `xy`, set **x column** to `longitude` and **y column** to `latitude`.

Longitude is x, latitude is y. If your map looks tipped on its side, they are swapped.

## 3. Choose a projection

The Earth is round and your screen is flat, so every map distorts something. Add a `reproject` and set **crs** to `EPSG:2154`, the usual choice for France. Distances are now in metres.

For another country, search the web for "EPSG" and its name.

## 4. Draw it

Add a Grapher, `geo_plot`. Set **size by** and **color by** to `population_thousands`, **size min** to `20` and **size max** to `600`.

## What you see

Paris dwarfs everything else. The other large cities sit mostly near the coasts and borders, leaving the centre fairly empty.

## Try next

- Wire a map of the country's borders into the `overlay` input.
- To colour regions instead of points, load a map file with [`geojson_loader`](../../nodes/loading.md#geojson_loader), then join your numbers to it with [`merge`](../../nodes/transform.md#merge).

Finished file: [7_map.json](../../../examples/tutorials/7_map.json) (after opening it, use **Browse…** to point the first node at your copy of the data) · **Next:** [Write your own model](8-structural-model.md)
