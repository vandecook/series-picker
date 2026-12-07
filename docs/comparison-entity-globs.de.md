# Alternative: `entity_globs` mit Namenspräfix

[English](comparison-entity-globs.md) · **Deutsch** · [README](../README.de.md)

Series Picker ist nicht der einzige Weg, Neustarts zu vermeiden. Ein Tipp aus
der simon42-Community
([Thread](https://community.simon42.com/t/tip-fuer-sensoren-bei-include-im-recorder-ohne-neustart/91156))
nutzt einen Glob-Filter im YAML. Diese Seite vergleicht beide Ansätze ehrlich.

## So funktioniert der Glob-Ansatz

Der Filter im YAML wird einmal geschrieben und danach nie mehr geändert:

```yaml
recorder:
  include:
    entity_globs:
      - sensor.db_*
```

Um einen Sensor auszuwählen, benennt man seine Entity-ID so um, dass sie zum
Muster passt, zum Beispiel `sensor.wohnzimmer_temperatur` →
`sensor.db_wohnzimmer_temperatur`. Zum Abwählen entfernt man das Präfix. Das
YAML bleibt gleich; nur die Entity-ID ändert sich, und der Filter wird bei
jeder Zustandsänderung gegen die aktuelle Entity-ID geprüft. Deshalb ist kein
Neustart nötig.

Die native `influxdb`-Integration nutzt dieselbe Art von `include`-Filter mit
`entity_globs`, der Trick sollte dort also genauso wirken.

> **Von diesem Projekt nicht getestet.** Die Beschreibung oben beruht auf dem
> Forenbeitrag und darauf, wie der Entitätsfilter von Home Assistant
> funktioniert. Wir haben es nicht selbst ausprobiert.

## Vergleich

| | `entity_globs` + Präfix | Series Picker |
|---|---|---|
| Zusätzliche Software | Keine, nur Core | Custom-Integration (HACS) |
| Reife des Codes | Core-Code, gewartet und getestet | Jung, großteils KI-generiert, nicht gründlich geprüft |
| Neustart bei Änderung | Nein | Nein |
| Auswahl über | Umbenennen der Entity-ID | Label setzen (oder manuelle Liste) |
| Entity-ID bleibt gleich | **Nein** | Ja |
| InfluxDB®-Serie nach der Auswahl | **Neue Serie** (der Tag `entity_id` ändert sich) | Unverändert |
| Bestehende Grafana-Abfragen | Für jede umbenannte Entität anzupassen | Funktionieren weiter |
| Automationen, Skripte, Dashboards | Auf die neue Entity-ID anzupassen | Unberührt |
| Auswahl über Gerät oder Bereich | Nein | Ja (Label-Vererbung, abschaltbar) |
| Heartbeat für selten ändernde Entitäten | Nein | Ja (Feld `_heartbeat`) |
| Mehrere Ziele mit unterschiedlicher Auswahl | Mehrere Präfixe; eine Entity-ID kann nur eines tragen | Eine Instanz pro Ziel, jede mit eigenen Labels |
| Entitäten ohne Unique-ID | In der Oberfläche nicht umbenennbar | Manuelle Liste |
| Wirkt auch für den Recorder | Ja | Nein (nur InfluxDB®) |
| Pufferung bei Ausfällen | Core-Verhalten (kurzer Rückstau, dann verworfen) | Begrenzter Puffer, Wiederholung mit Backoff |

## Der Kernpunkt: Die Entity-ID ist Teil der Daten

In InfluxDB® wird die Entity-ID als Tag `entity_id` gespeichert. Wer
`sensor.temperatur` in `sensor.db_temperatur` umbenennt, beginnt daher eine
neue Serie: Die alte Historie bleibt unter dem alten Namen, neue Daten landen
unter dem neuen, und jedes Grafana-Panel, das nach `entity_id` filtert, zeigt
eine Lücke oder gar nichts.

Für den Recorder ist das weniger schlimm: Soweit wir wissen, übernimmt Home
Assistant die Recorder-Historie, wenn eine Entität in der Entity-Registry
umbenannt wird (von diesem Projekt nicht geprüft).

## Wann was

- **Recorder:** Der Glob-Ansatz ist eine gute, billige Lösung. Series Picker
  deckt den Recorder gar nicht ab.
- **InfluxDB® mit bestehenden Daten und Grafana-Dashboards:** Series Picker,
  weil es auswählt, ohne Entity-IDs zu ändern.
- **Neue InfluxDB®-Installation ohne Altdaten**, wenn du keinen Heartbeat und
  keine Auswahl über Gerät/Bereich brauchst: Der Glob-Ansatz ist eine
  ernsthafte, einfachere Alternative und läuft komplett auf gewartetem
  Core-Code.

---

InfluxDB® und InfluxData® sind eingetragene Marken der InfluxData Inc., die
mit diesem Projekt nicht verbunden ist und es nicht unterstützt.
