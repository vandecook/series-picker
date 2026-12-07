# Alternative: `entity_globs` with a name prefix

**English** · [Deutsch](comparison-entity-globs.de.md) · [README](../README.md)

Series Picker is not the only way to avoid restarts. A tip from the simon42
community
([thread](https://community.simon42.com/t/tip-fuer-sensoren-bei-include-im-recorder-ohne-neustart/91156))
uses a glob filter in YAML. This page compares the two approaches honestly.

## How the glob approach works

The filter in YAML is written once and then never changed:

```yaml
recorder:
  include:
    entity_globs:
      - sensor.db_*
```

To select a sensor, you rename its entity ID so that it matches the pattern,
for example `sensor.living_room_temperature` → `sensor.db_living_room_temperature`.
To deselect it, you remove the prefix. The YAML stays the same; only the
entity ID changes, and the filter is checked against the current entity ID on
every state change. So no restart is needed.

The core `influxdb` integration uses the same kind of `include` filter, with
`entity_globs`, so the trick should work there too.

> **Not tested by this project.** The description above is based on the forum
> post and on how Home Assistant's entity filter works. We have not run it
> ourselves.

## Comparison

| | `entity_globs` + prefix | Series Picker |
|---|---|---|
| Extra software | None, core only | Custom integration (HACS) |
| Code maturity | Core code, maintained and tested | Young, largely AI-generated, not thoroughly reviewed |
| Restart on change | No | No |
| How you select | Rename the entity ID | Add a label (or use the manual list) |
| Entity ID stays the same | **No** | Yes |
| InfluxDB® series after selecting | **New series** (the `entity_id` tag changes) | Unchanged |
| Existing Grafana queries | Must be changed for every renamed entity | Keep working |
| Automations, scripts, dashboards | Must be updated for the new entity ID | Untouched |
| Select by device or area | No | Yes (label inheritance, can be switched off) |
| Heartbeat for rarely changing entities | No | Yes (`_heartbeat` field) |
| Several targets with different selections | Several prefixes; one entity ID can carry only one | One instance per target, each with its own labels |
| Entities without a unique ID | Cannot be renamed in the UI | Manual list |
| Works for the recorder | Yes | No (InfluxDB® only) |
| Buffering on outages | Core behavior (short backlog, then dropped) | Bounded buffer, retry with backoff |

## The main point: the entity ID is part of the data

In InfluxDB®, the entity ID is stored as the `entity_id` tag. Renaming
`sensor.temperature` to `sensor.db_temperature` therefore starts a new series:
the old history stays under the old name, the new data goes to the new name,
and any Grafana panel that filters by `entity_id` shows a gap or nothing.

For the recorder this matters less: as far as we know, Home Assistant carries
the recorder history over when an entity is renamed in the entity registry
(not verified by this project).

## When to use which

- **Recorder:** the glob approach is a good, cheap solution. Series Picker
  does not cover the recorder at all.
- **InfluxDB® with existing data and Grafana dashboards:** Series Picker,
  because it selects without changing entity IDs.
- **New InfluxDB® setup without old data**, if you do not need heartbeats or
  selection by device/area: the glob approach is a serious, simpler
  alternative, and it runs entirely on maintained core code.

---

InfluxDB® and InfluxData® are trademarks registered by InfluxData Inc., which
is not affiliated with, and does not endorse, this project.
