# EC2 run evidence

On December 1, 2026, an Amazon Linux 2023 t3.micro in us-east-1 ran the public v1.0.0 image. The container wrote JSON and SQLite to the host bind mount at /opt/solar-etl/output. The saved JSON matches expected/daily.json.

Project output excerpt from the EC2 system console:

```text
ghcr.io/enchien8/ds2022-data-project1@sha256:8358158864e5609cddbce837a0d0c42f24c955a2fa7975e0090127803d43fda1
+ docker run --rm --mount type=bind,source=/opt/solar-etl/output,target=/output ghcr.io/enchien8/ds2022-data-project1:v1.0.0 python etl.py --database /output/daily.sqlite
read=8 invalid=2 duplicates=1 written=4 elapsed_seconds=0.013
+ docker run --rm ghcr.io/enchien8/ds2022-data-project1:v1.0.0 python -m unittest discover -s tests -v
test_complete_sample_matches_expected_output (test_etl.PipelineTests.test_complete_sample_matches_expected_output) ... ok
test_database_matches_json_and_replaces_prior_rows (test_etl.PipelineTests.test_database_matches_json_and_replaces_prior_rows) ... [   76.994388] cloud-init[1957]: test_complete_sample_matches_expected_output (test_etl.PipelineTests.test_complete_sample_matches_expected_output) ... ok
ok
test_extract_reads_sample_fields (test_etl.PipelineTests.test_extract_reads_sample_fields) ... ok
test_load_preserves_expected_fields_and_values (test_etl.PipelineTests.test_load_preserves_expected_fields_and_values) ... ok
test_missing_negative_and_invalid_dates_are_rejected (test_etl.PipelineTests.test_missing_negative_and_invalid_dates_are_rejected) ... ok
test_transform_normalizes_site_and_deduplicates_before_summing (test_etl.PipelineTests.test_transform_normalizes_site_and_deduplicates_before_summing) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.022s

OK
read=8 invalid=2 duplicates=1 written=4 elapsed_seconds=0.004
+ echo SOLAR_ETL_PERSISTED_OUTPUT
SOLAR_ETL_PERSISTED_OUTPUT
+ ls -l /opt/solar-etl/output
total 16
-rw-r--r--. 1 root root   315 Dec  1 19:37 daily.json
-rw-r--r--. 1 root root 12288 Dec  1 19:37 daily.sqlite
+ cat /opt/solar-etl/output/daily.json
[
  {
    "date": "2026-10-01",
    "site": "north",
    "watt_hours": 1750
  },
  {
    "date": "2026-10-01",
    "site": "south",
    "watt_hours": 1200
  },
  {
    "date": "2026-10-02",
    "site": "north",
    "watt_hours": 900
  },
  {
    "date": "2026-10-02",
    "site": "south",
    "watt_hours": 0
  }
]
+ echo SOLAR_ETL_EC2_SUCCESS
SOLAR_ETL_EC2_SUCCESS
```
