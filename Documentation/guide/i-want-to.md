# I want to…

Find your task, then follow the link.

## Bring data in

| I want to… | Use |
|---|---|
| open a CSV file | [`csv_loader`](../nodes/loading.md#csv_loader) |
| open an Excel file | [`excel_loader`](../nodes/loading.md#excel_loader) |
| load data from the internet | [`web_loader`](../nodes/loading.md#web_loader) |
| practise without a file | [`example_data`](../nodes/loading.md#example_data) |
| open a map | [`geojson_loader`](../nodes/loading.md#geojson_loader), [`shapefile_loader`](../nodes/loading.md#shapefile_loader) |
| have my dates understood as dates | [Dates in text files](../nodes/loading.md#dates-in-text-files) |

## Clean it

| I want to… | Use |
|---|---|
| remove rows with gaps | [`drop_na`](../nodes/transform.md#drop_na) |
| fill the gaps | [`fill_na`](../nodes/transform.md#fill_na) |
| keep some rows only | [`row_filter`](../nodes/transform.md#row_filter) |
| keep some columns only | [`column_filter`](../nodes/transform.md#column_filter) |
| turn text into numbers or dates | [`change_type`](../nodes/transform.md#change_type) |
| calculate a new column | [`custom_operation`](../nodes/transform.md#custom_operation) |
| fix category names | [`rename_categories`](../nodes/transform.md#rename_categories) |

## Summarise and combine

| I want to… | Use |
|---|---|
| get a total or an average per group | [`group_by`](../nodes/transform.md#group_by) |
| build a two-way table, as in Excel | [`pivot_table`](../nodes/transform.md#pivot_table) |
| get totals per day, week or month | [`resample_datetime`](../nodes/transform.md#resample_datetime) |
| match two tables on a shared column, as with VLOOKUP | [`merge`](../nodes/transform.md#merge) |
| stack two tables | [`concat`](../nodes/transform.md#concat) |
| turn ages into age groups | [`bin`](../nodes/transform.md#bin) |

## Show it

| I want to… | Use |
|---|---|
| choose a chart | [Which one?](../nodes/grapher.md) |
| draw a map | [`geo_plot`](../nodes/grapher.md#geo_plot) |
| build a one-page report | [The Dashboard tab](../panels/dashboard.md) |
| put a table in a report | [`table_viewer`](../nodes/grapher.md#table_viewer) |

## Answer a question

| I want to know… | Use |
|---|---|
| whether two groups really differ | [`independent_samples_test`](../nodes/statistics.md#independent_samples_test) |
| whether more than two groups differ | [`independent_samples_test`](../nodes/statistics.md#independent_samples_test) with `test` set to `anova` or `kruskal` |
| whether two numbers move together | [`correlation_test`](../nodes/statistics.md#correlation_test) |
| how much one thing changes with another | [`regression`](../nodes/statistics.md#regression) |
| what comes next in a series | [`auto_arima`](../nodes/statistics.md#auto_arima) |
| which groups hide in my data | [`kmeans_fit`](../nodes/model.md#kmeans_fit) |

## Predict

| I want to… | Use |
|---|---|
| predict a category or a number | [Which model?](../nodes/model.md) |
| know how good the prediction is | [`model_scores`](../nodes/model.md#model_scores) |
| know which columns matter | [`model_coeffs`](../nodes/model.md#model_coeffs) |
| predict for new rows | [`predict`](../nodes/model.md#predict) |

## Save and share

| I want to… | Use |
|---|---|
| save a chart as an image or a PDF | [`export_figure`](../nodes/export.md#export_figure) |
| save a table for Excel | [`export_table`](../nodes/export.md#export_table) |
| save my work | **File ▸ Save** |
| give my pipeline to someone who codes | [Export to Python](../features.md#export-to-python) |
