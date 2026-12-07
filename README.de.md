<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/series_picker/brand/dark_icon.png">
  <img src="custom_components/series_picker/brand/icon.png" alt="Series-Picker-Symbol" width="96" height="96" align="right">
</picture>

# Series Picker

[![Tests](https://github.com/vandecook/series-picker/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/vandecook/series-picker/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/vandecook/series-picker)](https://github.com/vandecook/series-picker/releases)
[![HACS: custom repository](https://img.shields.io/badge/HACS-custom%20repository-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories/)
[![License: MIT](https://img.shields.io/github/license/vandecook/series-picker)](LICENSE)

[English](README.md) · **Deutsch** · [Installationsanleitung](docs/installation.de.md) · [Roadmap](ROADMAP.de.md) · [Alternative: entity_globs](docs/comparison-entity-globs.de.md)

Schreibt ausgewählte Home-Assistant-Entitäten nach InfluxDB®, ausgewählt über
**Labels**. Änderungen wirken sofort, **ohne Neustart von Home Assistant**.

Series Picker ist ein freies, unabhängiges Open-Source-Projekt (MIT-Lizenz).
Es gibt es aus einem Grund: Bei der nativen `influxdb`-Integration stehen die
zu schreibenden Entitäten im YAML, und jede Änderung braucht einen Neustart
von Home Assistant. Series Picker macht diese Neustarts überflüssig: Entitäten
werden per Label oder Liste in der Oberfläche ausgewählt, die Änderung gilt
sofort.

> **Status: v0.3, frühe Version.** Mit automatischen Tests abgedeckt (über 95 %
> des Codes jedes Moduls). Ein Vorabstand von 0.2 lief zwei Wochen in einer
> echten Installation neben der nativen Integration, mit zwei Entitäten: Die
> Punkte stimmten in Anzahl, Werten und Schema mit denen der nativen
> Integration überein. Dabei fielen auch die beiden Fehler auf, die 0.3
> behebt (kein Startwert nach einem Neustart, fehlende Punkte beim
> Herunterfahren); die Korrekturen sind mit Tests abgedeckt, aber noch nicht
> in einer echten Installation getestet. Der Code ist großteils KI-generiert (Claude
> von Anthropic) und nicht gründlich geprüft. Er verwaltet deinen
> InfluxDB-Token, also prüf ihn und fang mit einem Test-Bucket an.
> Fehlerberichte und Testergebnisse sind sehr willkommen.

## Funktionen

- **Auswahl per Label:** Labels für "bei Änderung schreiben" und für "bei
  Änderung und als Heartbeat schreiben". Labels an Gerät oder Bereich zählen
  mit (abschaltbar).
- **Manuelle Liste** für Entitäten, die keine Labels tragen können (zum
  Beispiel ohne Unique-ID), und eine **Übersicht** über alles, was geschrieben
  wird.
- **Kompatibel mit der nativen `influxdb`-Integration:** gleiche Measurements,
  Tags und Felder. Ihre YAML-Optionen (`default_measurement`, `tags`,
  `tags_attributes`, `ignore_attributes`, `component_config`, …) werden in der
  Oberfläche eingestellt, bestehende Abfragen und Dashboards funktionieren
  weiter.
- **Heartbeat:** Entitäten, die sich selten ändern, werden regelmäßig erneut
  geschrieben, damit Graphen keine Lücken haben.
- **Startwert beim Start:** einstellbar (aktuelle Zeit, eigener Zeitstempel des
  Zustands oder aus).
- **Zuverlässiges Schreiben:** Pakete (1 s oder 100 Punkte), begrenzter Puffer
  (50.000 Punkte), Wiederholung mit Backoff.
- **Diagnose-Sensoren:** erfasste Entitäten, wartende, geschriebene und
  verworfene Punkte, Schreibfehler, letzter erfolgreicher Schreibvorgang.
- **Mehrere Instanzen:** ein Eintrag pro Bucket oder Server, jeweils mit eigenen
  Labels.

Unterstützt: **InfluxDB 2.x**. Backends für 1.x und 3.x sind geplant, aber
derzeit arbeitet niemand daran, weil der Maintainer diese Versionen nicht
nutzt. Beiträge sind willkommen; die Backend-Schnittstelle ist dafür gebaut.

## Installation

Benötigt Home Assistant 2026.10 oder neuer.

1. **HACS** → Menü (drei Punkte) → **Benutzerdefinierte Repositories** →
   `https://github.com/vandecook/series-picker`, Typ **Integration**.
2. **Series Picker** herunterladen, Home Assistant neu starten.
3. Zwei Labels anlegen, zum Beispiel `influx` und `influx-heartbeat`.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Series
   Picker:** InfluxDB-Version, Verbindung (URL, Organisation, Bucket, Token mit
   Schreibrecht), Labels, Datenformat.
5. Die Labels an Entitäten, Geräte oder Bereiche hängen.

Alle Schritte und Einstellungen, Umstieg von der nativen Integration und
Fehlersuche: **[Installationsanleitung](docs/installation.de.md)**.

Schreibt die native `influxdb`-Integration dieselben Entitäten in denselben
Bucket, landen sie doppelt. Einen eigenen Bucket nehmen oder sie aus ihrem
`include` entfernen.

## Heartbeat-Markierung

Heartbeat-Punkte und der Startwert einer neu ausgewählten Entität tragen ein
**Feld** `_heartbeat=true`; Änderungspunkte haben kein Zusatzfeld. Ein Feld
statt eines Tags hält alle Punkte einer Entität in einer Series, Graphen zeigen
also eine durchgehende Linie. Mit der Option "Zeit der letzten
Zustandsänderung" bekommt der Startwert beim Start stattdessen das Feld
`_startup=true`.

Abfragen, die **Änderungen zählen**, müssen Heartbeat-Punkte weglassen:

```flux
from(bucket: "ha")
  |> range(start: -24h)
  |> filter(fn: (r) => r.entity_id == "my_sensor"
      and (r._field == "value" or r._field == "_heartbeat"))
  |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")
  |> filter(fn: (r) => not exists r._heartbeat)
```

Graphen, Mittelwerte und `last()` können alle Punkte verwenden.

## Roadmap

Als Nächstes: Puffer-Einstellungen (M4), Import aus dem nativen
YAML (M7). InfluxDB 1.x und 3.x (M5, M6) sind geplant, ruhen aber, bis jemand,
der sie nutzt, sie beisteuert. Details: [ROADMAP.de.md](ROADMAP.de.md).

## Entwicklung

```bash
pip install -r requirements_test.txt
pytest
```

Tests gegen ein echtes InfluxDB 2 laufen, wenn `INFLUXDB_V2_URL`,
`INFLUXDB_V2_TOKEN`, `INFLUXDB_V2_ORG` und `INFLUXDB_V2_BUCKET` gesetzt sind;
die CI führt sie bei jedem Pull Request in einem Container aus. Details zum
Schema: [docs/core-schema-audit.md](docs/core-schema-audit.md).

Qualitätsskala: eine Selbsteinschätzung nach Home Assistants
[Integration Quality Scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/)
steht in
[quality_scale.yaml](custom_components/series_picker/quality_scale.yaml):
Alle Regeln für Bronze und Silber sind erfüllt. Das ist keine offizielle
Stufe; Home Assistant bewertet keine Custom Integrations. Mit Claude Code prüft der Skill `ha-quality-scale-verify` (in
`.claude/skills/`, übernommen aus Home Assistant Core) einzelne Regeln oder
eine ganze Stufe.

Beiträge sind willkommen: Tests mit deinem eigenen Setup, Backends,
Übersetzungen. Größere Änderungen bitte vorher in einem Issue besprechen.
Produktnamen von InfluxData nur beschreibend verwenden.

## Lizenz

[MIT](LICENSE)

## Haftungsausschluss

InfluxDB® und InfluxData® sind eingetragene Marken der InfluxData Inc., die
mit diesem Projekt nicht verbunden ist und es nicht unterstützt. Series Picker
ist ein unabhängiges Community-Projekt; die Namen werden nur zur Beschreibung
der Kompatibilität verwendet. Bis Version 0.1.0 hieß das Projekt
„Influx Picker“.
