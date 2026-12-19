# Data engineering and science

## Choosing the engine
- < ~1 GB, exploratory, ecosystem glue -> pandas (use `pd.options.mode.copy_on_write = True`).
- Larger-than-RAM single machine, speed -> polars lazy API (`scan_parquet` ... `.collect()`), or duckdb SQL on parquet/CSV.
- Cluster / lakehouse -> pyspark + Delta Lake.
- Interchange and storage: parquet via pyarrow; avoid CSV for intermediates.

## pandas
- Vectorize; no `iterrows` in pipelines. Avoid chained assignment; use `.loc` or `assign`.
- Set explicit `dtype`s on read (`dtype_backend="pyarrow"` when useful); parse dates explicitly.
- Money columns: `Decimal` objects or integer cents, never float64.
- Do not `inplace=True`; chain with `.pipe()` for named steps.

## polars / duckdb
- Prefer expressions over `map_elements`/UDFs. Keep pipelines lazy until the last step.
- duckdb: parameterized queries (`con.execute(sql, [params])`), never f-string user input.
  Query dataframes/parquet in place instead of loading everything.

## pyspark + delta
- Define schemas explicitly; avoid `inferSchema` in production.
- Avoid Python UDFs when built-in functions exist; use `broadcast` for small dimension joins.
- Idempotent writes: Delta `MERGE` or partition overwrite (`replaceWhere`), not append-on-retry.
- Test transforms with `chispa` (`assert_df_equality`) on tiny local DataFrames; keep transforms as pure `DataFrame -> DataFrame` functions.

## Pipeline design
- Separate extract / transform / load; transforms are pure and unit-testable.
- Make runs idempotent and restartable; log row counts at each stage.
- Validate at boundaries (schema, nulls, uniqueness, ranges) and fail loudly; quarantine bad rows instead of dropping silently.
- Config (paths, dates, credentials) via args/env, not literals.

## Notebooks
- Exploration only; move reusable logic to modules under `src/`. Strip outputs before committing.
