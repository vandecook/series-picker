<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/series_picker/brand/dark_icon.png">
  <img src="custom_components/series_picker/brand/icon.png" alt="Series Picker icon" width="96" height="96" align="right">
</picture>

# Series Picker

[![Tests](https://github.com/vandecook/series-picker/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/vandecook/series-picker/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/vandecook/series-picker)](https://github.com/vandecook/series-picker/releases)
[![HACS: custom repository](https://img.shields.io/badge/HACS-custom%20repository-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories/)
[![License: MIT](https://img.shields.io/github/license/vandecook/series-picker)](LICENSE)

**English** · [Deutsch](README.de.md) · [Installation guide](docs/installation.md) · [Roadmap](ROADMAP.en.md) · [Alternative: entity_globs](docs/comparison-entity-globs.md)

Write selected Home Assistant entities to InfluxDB®, chosen with **labels**.
Changes take effect immediately, **without restarting Home Assistant**.

Series Picker is a free, independent open-source project (MIT license). It
exists for one reason: with the core `influxdb` integration, the entities to
write are set in YAML, and every change needs a restart of Home Assistant.
Series Picker removes these restarts: you pick entities with labels or a list
in the UI, and the change applies at once.

> **Status: v0.3, early version.** Covered by automated tests (above 95% of
> the code of every module). A pre-release of 0.2 ran for two weeks in one
> real installation next to the core integration, with two entities: the
> points matched those of the core integration in count, values and schema.
> That run also found the two bugs fixed in 0.3 (no snapshot after a restart,
> points missing at shutdown); the fixes are covered by tests but not yet
> tested in a real installation. The code is largely AI-generated (Claude by
> Anthropic) and not thoroughly reviewed. It handles your InfluxDB token, so
> review it and start with a test bucket. Bug reports and test results are
> very welcome.

## Features

- **Selection by label:** labels for "write on change" and for "write on
  change plus heartbeat". Labels on a device or area count too (can be switched
  off).
- **Manual list** for entities that cannot carry labels (for example without a
  unique ID), and an **overview** of everything that is written.
- **Compatible with the core `influxdb` integration:** same measurements, tags
  and fields. Its YAML options (`default_measurement`, `tags`,
  `tags_attributes`, `ignore_attributes`, `component_config`, …) are set in the
  UI, so existing queries and dashboards keep working.
- **Heartbeat:** entities that rarely change are written again periodically, so
  graphs have no gaps.
- **Snapshot at start:** configurable (current time, the state's own timestamp,
  or off).
- **Reliable writing:** batches (1 s or 100 points), bounded buffer
  (50,000 points), retry with backoff.
- **Diagnostic sensors:** tracked entities, queued, written and dropped
  points, write errors, last successful write.
- **Multiple instances:** one entry per bucket or server, each with its own
  labels.

Supported: **InfluxDB 2.x**. Backends for 1.x and 3.x are planned, but nobody
is working on them right now because the maintainer does not use these
versions. Contributions are welcome; the backend interface is built for it.

## Installation

Requires Home Assistant 2026.10 or newer.

1. **HACS** → menu (three dots) → **Custom repositories** →
   `https://github.com/vandecook/series-picker`, type **Integration**.
2. Download **Series Picker**, restart Home Assistant.
3. Create two labels, for example `influx` and `influx-heartbeat`.
4. **Settings → Devices & services → Add integration → Series Picker:**
   InfluxDB version, connection (URL, organization, bucket, token with write
   permission), labels, data format.
5. Put the labels on entities, devices or areas.

Every step and setting, migration from the core integration and
troubleshooting: **[installation guide](docs/installation.md)**.

If the core `influxdb` integration writes the same entities to the same bucket,
they are written twice. Use a separate bucket or remove them from its
`include`.

## Heartbeat marking

Heartbeat points and the snapshot of a newly selected entity carry a **field**
`_heartbeat=true`; change points carry no extra field. A field instead of a tag
keeps all points of an entity in one series, so graphs show one continuous
line. With the option "time of the last state change", the snapshot at start
gets the field `_startup=true` instead.

Queries that **count changes** must leave out heartbeat points:

```flux
from(bucket: "ha")
  |> range(start: -24h)
  |> filter(fn: (r) => r.entity_id == "my_sensor"
      and (r._field == "value" or r._field == "_heartbeat"))
  |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")
  |> filter(fn: (r) => not exists r._heartbeat)
```

Graphs, averages and `last()` can use all points.

## Roadmap

Next: buffer settings (M4), import from the core YAML (M7).
InfluxDB 1.x and 3.x (M5, M6) are planned, but on hold until someone who uses
them contributes. Details: [ROADMAP.en.md](ROADMAP.en.md).

## Development

```bash
pip install -r requirements_test.txt
pytest
```

Tests against a real InfluxDB 2 run when `INFLUXDB_V2_URL`,
`INFLUXDB_V2_TOKEN`, `INFLUXDB_V2_ORG` and `INFLUXDB_V2_BUCKET` are set; CI
runs them in a container on every pull request. Schema details:
[docs/core-schema-audit.md](docs/core-schema-audit.md).

Quality scale: a self-assessment against Home Assistant's
[integration quality scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/)
is in
[quality_scale.yaml](custom_components/series_picker/quality_scale.yaml):
all Bronze and Silver rules are met. This is not an official tier; Home
Assistant does not rate custom integrations. With Claude Code, the `ha-quality-scale-verify` skill (in `.claude/skills/`,
adapted from Home Assistant Core) checks single rules or a whole tier.

Contributions are welcome: tests against your own setup, backends,
translations. Please open an issue before larger changes. Use InfluxData
product names descriptively only.

## License

[MIT](LICENSE)

## Disclaimer

InfluxDB® and InfluxData® are trademarks registered by InfluxData Inc., which
is not affiliated with, and does not endorse, this project. Series Picker is
an independent community project; the names are used only to describe
compatibility. The project was called "Influx Picker" until version 0.1.0.
