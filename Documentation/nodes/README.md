# All nodes, A to Z

Looking for a task rather than a name? See [I want to…](../guide/i-want-to.md)

<!-- gen: all-nodes -->
Ruyso has **134 nodes**.

| Node | Found under | In one line |
|---|---|---|
| [`adaboost_fit`](model.md#adaboost_fit) | Model | Builds simple trees one after another, focusing on the rows that were wrong. |
| [`agglomerative_clustering_fit`](model.md#agglomerative_clustering_fit) | Model | Builds groups by merging the closest rows step by step. |
| [`aggregate`](transform.md#aggregate) | Transformer | Gives one row per group, with the columns and summaries you choose. |
| [`arima`](statistics.md#arima) | Statistics | Forecasts a series from its own past, with settings you choose. |
| [`association_test`](statistics.md#association_test) | Statistics | Tests whether two text columns are linked. |
| [`auto_arima`](statistics.md#auto_arima) | Statistics | Finds good forecasting settings by itself, then forecasts. |
| [`autocorrelogram`](grapher.md#autocorrelogram) | Grapher | Shows how much a series depends on its own past. |
| [`bin`](transform.md#bin) | Transformer | Cuts a numeric column into ranges. |
| [`box_plot`](grapher.md#box_plot) | Grapher | Compares how a number is spread across groups. |
| [`calibration_curve_plot`](grapher.md#calibration_curve_plot) | Grapher | Shows whether the model's probabilities can be trusted. |
| [`change_type`](transform.md#change_type) | Transformer | Converts a column to another type, such as text to a number or a date. |
| [`column_filter`](transform.md#column_filter) | Transformer | Keeps or removes columns. |
| [`combine_datetime`](transform.md#combine_datetime) | Transformer | Builds one date column from separate year, month and day columns. |
| [`concat`](transform.md#concat) | Transformer | Stacks two tables, one under the other or side by side. |
| [`confusion_matrix_plot`](grapher.md#confusion_matrix_plot) | Grapher | Shows which categories the model mixes up. |
| [`correlation_test`](statistics.md#correlation_test) | Statistics | Tests whether two numeric columns move together. |
| [`covariance_matrix`](transform.md#covariance_matrix) | Transformer | Shows how every pair of numeric columns moves together. |
| [`csv_loader`](loading.md#csv_loader) | Data Loader | Reads a CSV file: plain text with one row per line and a separator between columns. |
| [`custom_operation`](transform.md#custom_operation) | Transformer | Runs a few lines of Python of your own on the table. |
| [`dataframe_to_geo`](transform.md#dataframe_to_geo) | Transformer | Turns a table with longitude and latitude columns into a map table. |
| [`dbscan_fit`](model.md#dbscan_fit) | Model | Finds dense areas and marks isolated rows as noise. |
| [`decision_tree_fit`](model.md#decision_tree_fit) | Model | Predicts by asking a series of yes/no questions. |
| [`density_2d`](grapher.md#density_2d) | Grapher | Shows where points pile up, when there are too many to tell apart. |
| [`det_curve_plot`](grapher.md#det_curve_plot) | Grapher | Shows the two kinds of mistake against each other. |
| [`diff`](transform.md#diff) | Transformer | Calculates the change from one row to an earlier one. |
| [`drop_na`](transform.md#drop_na) | Transformer | Removes rows that have empty cells. |
| [`dtype_filter`](transform.md#dtype_filter) | Transformer | Keeps columns of a certain kind, such as all the numbers. |
| [`elastic_net_fit`](model.md#elastic_net_fit) | Model | A mix of `ridge_fit` and `lasso_fit`. |
| [`example_data`](loading.md#example_data) | Data Loader | Loads one of 29 built-in datasets, with no file and no internet connection. |
| [`excel_loader`](loading.md#excel_loader) | Data Loader | Reads one sheet of an Excel workbook. |
| [`export_figure`](export.md#export_figure) | Exporter | Saves a chart as an image or a PDF. |
| [`export_geodata`](export.md#export_geodata) | Exporter | Saves a map table in a format mapping software can open. |
| [`export_table`](export.md#export_table) | Exporter | Saves a table as CSV, Excel or another format. |
| [`export_to_dashboard`](export.md#export_to_dashboard) | Exporter | Sends a chart to the [Dashboard tab](../panels/dashboard.md). |
| [`feather_loader`](loading.md#feather_loader) | Data Loader | Reads a Feather file, a format made for quick exchange between programs. |
| [`fill_na`](transform.md#fill_na) | Transformer | Fills empty cells. |
| [`fixed_width_loader`](loading.md#fixed_width_loader) | Data Loader | Reads text files where columns are lined up with spaces instead of a separator. |
| [`forecast_plot`](grapher.md#forecast_plot) | Grapher | Shows the past of a series and its forecast. |
| [`gaussian_mixture_fit`](model.md#gaussian_mixture_fit) | Model | Splits rows into oval groups that may overlap. |
| [`geo_buffer`](transform.md#geo_buffer) | Transformer | Grows every shape by a distance. |
| [`geo_clip`](transform.md#geo_clip) | Transformer | Cuts a layer to the outline of another, like a cookie cutter. |
| [`geo_density`](grapher.md#geo_density) | Grapher | Shows where points are concentrated on a map. |
| [`geo_dissolve`](transform.md#geo_dissolve) | Transformer | Merges the shapes of a group into one. |
| [`geo_explode`](transform.md#geo_explode) | Transformer | Splits a shape made of several parts into one row per part. |
| [`geo_measures`](transform.md#geo_measures) | Transformer | Adds measurements of each shape as new columns, such as its area. |
| [`geo_overlay`](transform.md#geo_overlay) | Transformer | Combines two layers of areas: their overlap, their union or their difference. |
| [`geo_plot`](grapher.md#geo_plot) | Grapher | Draws a map, coloured or sized by a column. |
| [`geo_to_dataframe`](transform.md#geo_to_dataframe) | Transformer | Turns a map table back into an ordinary table. |
| [`geofeather_loader`](loading.md#geofeather_loader) | Data Loader | Reads a map saved as Feather. |
| [`geojson_loader`](loading.md#geojson_loader) | Data Loader | Reads a GeoJSON file, the most common map format on the web. |
| [`geometry_op`](transform.md#geometry_op) | Transformer | Replaces each shape with a simpler or derived one, such as its centre. |
| [`geopackage_loader`](loading.md#geopackage_loader) | Data Loader | Reads one layer of a GeoPackage, the modern format used by QGIS. |
| [`geoparquet_loader`](loading.md#geoparquet_loader) | Data Loader | Reads a map saved as Parquet: compact and quick for large maps. |
| [`gradient_boosting_fit`](model.md#gradient_boosting_fit) | Model | Builds trees one after another, each correcting the last. |
| [`group_by`](transform.md#group_by) | Transformer | Gives one row per group, with every other column summarised the same way. |
| [`hdbscan_fit`](model.md#hdbscan_fit) | Model | Like `dbscan_fit`, without having to choose a distance. |
| [`head`](transform.md#head) | Transformer | Keeps the first rows. |
| [`heatmap_1d`](grapher.md#heatmap_1d) | Grapher | Shows one column as a strip of coloured cells. |
| [`heatmap_plot`](grapher.md#heatmap_plot) | Grapher | Crosses two text columns in a coloured grid. |
| [`histogram_plot`](grapher.md#histogram_plot) | Grapher | Shows how the values of one column are spread out. |
| [`ica`](statistics.md#ica) | Statistics | Separates mixed signals into independent sources. |
| [`independent_samples_test`](statistics.md#independent_samples_test) | Statistics | Tests whether a number differs between groups. |
| [`irf_plot`](grapher.md#irf_plot) | Grapher | Shows how a shock to one series spreads to the others over time. |
| [`json_loader`](loading.md#json_loader) | Data Loader | Reads a JSON file, the format many websites and programs export. |
| [`kmeans_fit`](model.md#kmeans_fit) | Model | Splits rows into a number of groups you choose. |
| [`knn_fit`](model.md#knn_fit) | Model | Predicts from the most similar rows. |
| [`lasso_fit`](model.md#lasso_fit) | Model | Linear regression that drops useless columns. |
| [`learning_curve_plot`](grapher.md#learning_curve_plot) | Grapher | Shows whether more data would help. Works for both kinds of model. |
| [`linear_regression_fit`](model.md#linear_regression_fit) | Model | Predicts a number as a weighted sum of the columns. |
| [`logistic_regression_fit`](model.md#logistic_regression_fit) | Model | Predicts a category, with a probability for each. |
| [`matplotlib_plot`](grapher.md#matplotlib_plot) | Grapher | The all-purpose chart: points, lines or bars from two columns. |
| [`merge`](transform.md#merge) | Transformer | Joins two tables that share a column, such as a customer number. |
| [`minibatch_kmeans_fit`](model.md#minibatch_kmeans_fit) | Model | A faster `kmeans_fit` for very large tables. |
| [`model_coeffs`](model.md#model_coeffs) | Model | Shows how much each column counts in the model. |
| [`model_scores`](model.md#model_scores) | Model | Measures how good a model is, on rows it has never seen. |
| [`multiple_testing`](statistics.md#multiple_testing) | Statistics | Corrects p-values when you have run many tests. |
| [`multivariate_timeseries_plot`](grapher.md#multivariate_timeseries_plot) | Grapher | Shows several series over the same period. |
| [`naive_bayes_fit`](model.md#naive_bayes_fit) | Model | Predicts a category from simple averages. Very fast. |
| [`normality_test`](statistics.md#normality_test) | Statistics | Tests whether a column follows the bell-shaped curve. |
| [`one_hot_encode`](transform.md#one_hot_encode) | Transformer | Turns a text column into one 0/1 column per value. |
| [`one_sample_test`](statistics.md#one_sample_test) | Statistics | Tests whether a column's average differs from a given value. |
| [`optim_diagnostic`](model.md#optim_diagnostic) | Model | Summarises an automatic tuning run in one row: the best score and the best settings. |
| [`optim_scores`](model.md#optim_scores) | Model | Lists every combination tried during automatic tuning, with its scores. |
| [`ordinal_encode`](transform.md#ordinal_encode) | Transformer | Turns a text column into one column of numbers: 0, 1, 2… |
| [`paired_test`](statistics.md#paired_test) | Statistics | Compares two measurements made on the same rows. |
| [`parquet_loader`](loading.md#parquet_loader) | Data Loader | Reads a Parquet file, a compact format made for large tables. |
| [`pca`](statistics.md#pca) | Statistics | Summarises many numeric columns in a few. |
| [`pca_corr_circle`](grapher.md#pca_corr_circle) | Grapher | Shows what the components of a `pca` are made of. |
| [`pca_scree_plot`](grapher.md#pca_scree_plot) | Grapher | Shows how much each component of a `pca` keeps. |
| [`pie_chart`](grapher.md#pie_chart) | Grapher | Shows the share of each category. |
| [`pivot`](transform.md#pivot) | Transformer | Spreads one column's values out into several columns. |
| [`pivot_table`](transform.md#pivot_table) | Transformer | Makes a summary table, like a pivot table in a spreadsheet. |
| [`precision_recall_plot`](grapher.md#precision_recall_plot) | Grapher | Shows the trade-off between finding every case and raising false alarms. |
| [`predict`](model.md#predict) | Model | Adds a model's predictions to a table as a new column. |
| [`qq_plot`](grapher.md#qq_plot) | Grapher | Checks whether a model's errors are bell-shaped. |
| [`random_forest_fit`](model.md#random_forest_fit) | Model | Combines the answers of many decision trees. |
| [`regression`](statistics.md#regression) | Statistics | Explains one column by others, and says how sure it is about each effect. |
| [`regression_plot`](grapher.md#regression_plot) | Grapher | Draws the trend between two numbers, with a band showing how sure it is. |
| [`rename_categories`](transform.md#rename_categories) | Transformer | Renames the values of a text column. |
| [`reproject`](transform.md#reproject) | Transformer | Converts a map to another coordinate system, moving the coordinates. |
| [`resample_datetime`](transform.md#resample_datetime) | Transformer | Changes the spacing of a time series, for example from daily to monthly. |
| [`resampling_test`](statistics.md#resampling_test) | Statistics | Tests by redrawing the data thousands of times, with few assumptions. |
| [`reset_index`](transform.md#reset_index) | Transformer | Renumbers the rows from 0. |
| [`residuals`](model.md#residuals) | Model | Lists the error made on each row, for a model that predicts numbers. |
| [`ridge_fit`](model.md#ridge_fit) | Model | Linear regression that keeps coefficients small. |
| [`roc_curve_plot`](grapher.md#roc_curve_plot) | Grapher | Shows how well the model separates two categories, at every level of caution. |
| [`row_filter`](transform.md#row_filter) | Transformer | Keeps the rows that match a condition. |
| [`sample`](transform.md#sample) | Transformer | Picks rows at random. |
| [`scaler`](transform.md#scaler) | Transformer | Puts numeric columns on the same scale. |
| [`seasonal_decompose`](statistics.md#seasonal_decompose) | Statistics | Splits a series into its trend, its repeating pattern and the rest. |
| [`set_crs`](transform.md#set_crs) | Transformer | Says which coordinate system a map already uses, without moving anything. |
| [`shapefile_loader`](loading.md#shapefile_loader) | Data Loader | Reads a Shapefile, the long-standing format of mapping software. |
| [`sort`](transform.md#sort) | Transformer | Puts rows in order. |
| [`spatial_filter`](transform.md#spatial_filter) | Transformer | Keeps the shapes that touch, or lie inside, another layer. |
| [`spatial_join`](transform.md#spatial_join) | Transformer | Adds information from a second layer according to position. |
| [`spectral_clustering_fit`](model.md#spectral_clustering_fit) | Model | Finds groups linked like chains or rings, which `kmeans_fit` would cut in pieces. |
| [`split_datetime`](transform.md#split_datetime) | Transformer | Breaks a date into year, month, weekday and so on. |
| [`stata_loader`](loading.md#stata_loader) | Data Loader | Reads a Stata `.dta` file. |
| [`structural_estimate`](model.md#structural_estimate) | Model | Finds the values that make your equations fit the data best. |
| [`structural_map`](model.md#structural_map) | Model | Says which symbols are columns; the others are the numbers to estimate. |
| [`structural_model`](model.md#structural_model) | Model | Holds a model written as equations, such as `y = a + b*x + e`. |
| [`svm_fit`](model.md#svm_fit) | Model | Finds the widest possible gap between categories. |
| [`table_viewer`](grapher.md#table_viewer) | Grapher | Turns a small table into a picture, for a report or a slide. |
| [`tail`](transform.md#tail) | Transformer | Keeps the last rows. |
| [`time_series_plot`](grapher.md#time_series_plot) | Grapher | Shows one number over time. |
| [`timeseries_test`](statistics.md#timeseries_test) | Statistics | Checks a series before you model it. |
| [`train_test_split`](transform.md#train_test_split) | Transformer | Sets some rows aside to test a model honestly. |
| [`tsne`](statistics.md#tsne) | Statistics | Places similar rows close together on a flat picture. |
| [`unpivot`](transform.md#unpivot) | Transformer | The reverse of `pivot`: stacks several columns into two. |
| [`var`](statistics.md#var) | Statistics | Models several series that influence one another, then forecasts them together. |
| [`var_acorr_plot`](grapher.md#var_acorr_plot) | Grapher | Checks that a `var` model has not left a pattern behind. |
| [`var_test`](statistics.md#var_test) | Statistics | Checks a `var` model, or asks whether one series helps predict another. |
| [`variance_test`](statistics.md#variance_test) | Statistics | Tests whether groups are equally spread out. |
| [`web_loader`](loading.md#web_loader) | Data Loader | Downloads a table from a web address: an open-data portal, a statistics office's API, a file shared online. |
<!-- /gen -->
