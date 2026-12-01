# Solar generation ETL

This pipeline turns individual solar meter readings into daily generation totals by site. The bundled CSV is an original synthetic dataset made for this project. It includes a duplicate, missing and negative readings, and a valid zero reading.

- **Extract:** Read a CSV with `reading_id`, `site`, `date` (YYYY-MM-DD), and `watt_hours` (nonnegative integer).
- **Transform:** Trim fields, normalize site names to lowercase, reject invalid readings, and keep the first valid row per reading ID. Sum watt-hours by date and site, then sort by date and site.
- **Load:** Save the summary to JSON and report record counts and elapsed time on stdout.

![ETL architecture](assets/architecture.svg)

## Run with Docker

Install and start Docker. From the repository root:

```sh
docker build -t solar-etl .
mkdir -p output
docker run --rm --mount "type=bind,source=$(pwd)/output,target=/output" solar-etl
```

The sample needs no credentials or environment variables. The result remains in `output/daily.json` on your machine after the container exits. The [expected output](expected/daily.json) lists four totals, including 1,750 Wh for the north site on October 1. The sample run reports eight rows read, two invalid rows, one duplicate, and four totals written.

To run all six tests inside the image:

```sh
docker run --rm solar-etl python -m unittest discover -s tests -v
```

## Credits and license

The project source and synthetic sample were created for DS2022 Data Project 1 with assistance from OpenAI Codex. The pipeline uses only the Python standard library. See [LICENSE](LICENSE).

## Save a database copy

Add the SQLite option to write the same daily totals to a database alongside the JSON:

```sh
mkdir -p output
docker run --rm --mount "type=bind,source=$(pwd)/output,target=/output" solar-etl python etl.py --database /output/daily.sqlite
```

The host file `output/daily.sqlite` contains the `daily_generation` table, keyed by date and site. Each run replaces the prior totals in one transaction. SQLite is embedded and needs no database credentials or environment variables.

## Run the versioned registry image

The public `v1.0.0` image runs the sample without a local build. It targets Linux on x86-64. On ARM hosts such as Apple Silicon, Docker needs x86-64 emulation.

```sh
mkdir -p output
docker run --rm --platform linux/amd64 --mount "type=bind,source=$(pwd)/output,target=/output" ghcr.io/enchien8/ds2022-data-project1:v1.0.0
```

The tag workflow builds the image, runs its tests, and pushes it to GitHub Container Registry.

## EC2 verification

See the [EC2 run evidence](docs/ec2-run.md) for the image digest, test results, and saved host output.
