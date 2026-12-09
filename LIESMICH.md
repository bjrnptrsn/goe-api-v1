# [go-eCharger (API v1)](https://github.com/bjrnptrsn/goe-api-v1) für Home Assistant

<p align="center">
  <a href="https://github.com/bjrnptrsn/goe-api-v1"><img src="https://raw.githubusercontent.com/bjrnptrsn/goe-api-v1/main/custom_components/goe_api_v1/brand/icon.png" alt="go-eCharger (API v1)-Logo" width="128"/></a>
</p>

<p align="center">
  <a href="#installation"><img src="https://img.shields.io/badge/HACS-Custom-orange.svg" alt="HACS - Home Assistant Community Store"/></a>
  <a href="https://github.com/bjrnptrsn/goe-api-v1/releases"><img src="https://img.shields.io/github/v/release/bjrnptrsn/goe-api-v1" alt="Release"/></a>
</p>

<p align="center">
  <a href="README.md">🇬🇧 English</a> · 🇩🇪 Deutsch
</p>

Eine lokale Home-Assistant-Integration für go-eCharger-Wallboxen, die die
ältere HTTP API v1 sprechen: Hardware V2 (und eventuell V1) mit Firmware vor
050.

## Funktionen

Jede Wallbox wird ein Gerät mit dieser Steuerung:

- **Ladestrom** in ganzen Ampere, vom Mindeststrom bis zum Maximalstrom. Er wird
  nicht dauerhaft gespeichert und lässt sich deshalb beliebig oft ändern, etwa
  fürs Laden mit PV-Überschuss. Ein Neustart der Wallbox kann ihn
  zurücksetzen.
- **Maximalstrom:** der höchste Ladestrom, dauerhaft in der Wallbox
  gespeichert. Der Speicher nutzt sich mit jeder Änderung ab, deshalb selten
  ändern; derselbe Wert wie bisher wird gar nicht geschrieben.
- **Mindeststrom:** der kleinste Ladestrom, etwa für ein Auto, das bei
  kleinem Strom schlecht lädt. Darunter lässt sich der Ladestrom nicht setzen,
  und ein kleinerer Wert, etwa aus der go-e-App, wird bei der nächsten Abfrage
  angehoben. 6 A bedeutet keine Einschränkung.
- **Laden erlaubt:** Laden starten oder stoppen.

Eine neue Einstellung wird sofort angezeigt und bei der nächsten Abfrage mit
dem verglichen, was die Wallbox meldet.

> [!IMPORTANT]
> Die Steuerung, auch das Anheben auf den Mindeststrom, braucht die lokale
> HTTP API v1 der Wallbox. Sie wird in der go-e-App unter „Internet →
> Erweiterte Einstellungen → Lokale HTTP API v1 erlauben“ eingeschaltet,
> während das Smartphone mit dem Hotspot der Wallbox verbunden ist; über die
> Cloud oder das Heim-WLAN kann der Schalter ausgegraut sein. Ohne die Freigabe
> funktionieren alle Sensoren, aber die Wallbox übernimmt keine Änderung.

Dazu diese Sensoren:

- **Leistung** des ladenden Autos, in kW.
- **Energie gesamt**, die die Wallbox über ihre Lebensdauer abgegeben hat,
  passend fürs Energie-Dashboard.
- **Energie Ladevorgang** des laufenden Ladevorgangs.
- **Fahrzeugstatus:** bereit ohne Fahrzeug, lädt, wartet auf Fahrzeug oder
  Laden beendet mit verbundenem Fahrzeug.
- **Fahrzeug verbunden** und **Ladestatus** als Ein/Aus-Sensoren, etwa für
  Automationen.
- **Fehler**, **Temperatur** und die Zahl der **Neustarts** der Wallbox, als
  Diagnose.
- **Spannung, Strom, Leistung und Leistungsfaktor je Phase** und die
  **Kabelcodierung**, als Diagnose, standardmäßig deaktiviert. Bei Bedarf in
  den Entitätseinstellungen aktivieren.

Die Integration fragt die Wallbox standardmäßig alle 10 Sekunden ab. Das
**Abfrageintervall** lässt sich unter Einstellungen → Geräte & Dienste →
go-eCharger (API v1) → Konfigurieren ändern. Antwortet die Wallbox nicht,
werden alle ihre Entitäten „nicht verfügbar“, statt alte Werte zu zeigen.
Bleibt sie länger als 15 Minuten stumm, erscheint unter Einstellungen →
Reparaturen eine Meldung; sie verschwindet von selbst, sobald die Wallbox
wieder antwortet.

## Unterstützte Wallboxen

- **Getestet:** go-eCharger Hardware V2 mit Firmware 042.
- **Ungetestet:** Hardware V1. Sie funktioniert vermutlich genauso, es stand
  aber kein Gerät zum Prüfen zur Verfügung.
- **Nicht unterstützt:** Hardware V3 und neuer (Firmware 050 und später).
  Dafür eine Integration für die go-e HTTP API v2 verwenden; die Einrichtung
  lehnt sie ab.

## Voraussetzungen

- Home Assistant 2026.11 oder neuer.
- Eine feste IP-Adresse der Wallbox, etwa per DHCP-Reservierung im Router: Die
  Integration erreicht die Wallbox über ihre Adresse.
- Für die Steuerung: die lokale HTTP API v1, in der go-e-App freigegeben
  (siehe oben).

## Installation

Die Integration wird über den **Marketplace** installiert:

[![Öffne deine Home-Assistant-Instanz und ein Repository im Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bjrnptrsn&repository=goe-api-v1&category=integration)

1. Auf den Button oben klicken. Er öffnet dieses Repository im Marketplace
   (**Einstellungen → Marketplace**); ein Repository außerhalb des
   Marketplace-Katalogs erfordert ein verknüpftes GitHub-Konto.
2. Auf **Installieren** klicken.
3. **Home Assistant neu starten.**
4. Die Wallbox mit dem Button unten hinzufügen oder unter **Einstellungen →
   Geräte & Dienste → Integration hinzufügen** nach **go-eCharger (API v1)**
   suchen. Die IP-Adresse der Wallbox eingeben.

[![Öffne deine Home-Assistant-Instanz und starte die Einrichtung einer neuen Integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=goe_api_v1)

<details>
<summary>Manuelle Installation (ohne Marketplace)</summary>

1. Das [neueste Release](https://github.com/bjrnptrsn/goe-api-v1/releases) herunterladen.
2. `custom_components/goe_api_v1` in den `custom_components`-Ordner kopieren.
3. **Home Assistant neu starten.**
4. Die Wallbox wie in Schritt 4 oben hinzufügen.

</details>

## Fehlerbehebung

| Problem | Lösung |
| :--- | :--- |
| Die Wallbox übernimmt keine Änderung | Die lokale HTTP API v1 in der go-e-App freigeben (siehe oben). |
| Einrichtung: „Die Wallbox antwortet nicht“ | Adresse prüfen und ob die Wallbox im Netzwerk ist. |
| Einrichtung: „nicht als go-eCharger mit HTTP API v1“ | Die Adresse gehört zu einem anderen Gerät, oder die Wallbox spricht keine API v1. |
| Einrichtung lehnt Firmware 050 oder neuer ab | Hardware V3 und neuer wird nicht unterstützt; eine Integration für die go-e HTTP API v2 verwenden. |
| Alle Entitäten sind „nicht verfügbar“ | Die Wallbox antwortet nicht: Strom und Netzwerk prüfen. Nach 15 Minuten erscheint unter Einstellungen → Reparaturen eine Meldung. |
| Die Wallbox hat eine neue IP-Adresse | Die Integration mit der neuen Adresse erneut hinzufügen; die bestehende Wallbox übernimmt sie und behält ihre Entitäten. |
| Der Ladestrom steht wieder auf dem Maximalstrom | Ein Neustart der Wallbox kann ihn zurücksetzen, weil er nicht dauerhaft gespeichert wird. Neu setzen oder von der Automation setzen lassen. |

### Debug-Logging

Mit Debug-Logging zeigt das Log jede Statusabfrage und ob sie geklappt hat,
und jedes Mal, wenn die Integration den Ladestrom auf den Mindeststrom
angehoben hat.

#### Option 1: Über die Oberfläche (für Probleme, die sich nachstellen lassen)

1. Zu **Einstellungen → Geräte & Dienste → go-eCharger (API v1)** gehen.
2. Auf das **⋮-Menü** (oben rechts) klicken und **Debug-Protokollierung
   aktivieren** wählen.
3. Das Problem nachstellen und die Protokollierung wieder deaktivieren. Die
   Datei wird automatisch heruntergeladen.

#### Option 2: Über YAML (für sporadische Probleme)

Dies in die `configuration.yaml` eintragen (erfordert einen Neustart):

```yaml
logger:
  default: info
  logs:
    custom_components.goe_api_v1: debug
```

Die Debug-Protokollierung bleibt dann auch über Neustarts aktiv, das Log
enthält die Details also schon, wenn ein Problem auftritt, das sich nicht
gezielt auslösen lässt. Den Eintrag danach wieder entfernen, da das Log
deutlich wächst.

#### Log finden und teilen

Unter **Einstellungen → System → Protokolle**. Die Seite zeigt standardmäßig
eine verdichtete Liste der Fehler und Warnungen; Debug-Einträge erscheinen erst
in der Rohansicht, die sich über das **⋮-Menü** öffnet. Über die
Download-Schaltfläche daneben lässt sich das Log als Datei speichern. Um nur
die Einträge der Integration zu teilen:

```bash
grep 'goe_api_v1' home-assistant_*.log > goe_api_v1.log
```

## Bekannte Einschränkungen

- Nur im lokalen Netzwerk: keine Cloud, kein MQTT.
- Änderungen von anderer Stelle, etwa aus der go-e-App, erscheinen bei der
  nächsten Statusabfrage, also bis zu einem Abfrageintervall später.
- Nach einer Änderung des Ladestroms folgen Strom und Leistung erst, wenn sich
  das Auto angepasst hat, einige Sekunden später; sie erscheinen bei der
  nächsten Abfrage.

## Mitwirken

Einen Fehler gefunden oder eine Idee? [Ein Issue öffnen](https://github.com/bjrnptrsn/goe-api-v1/issues) auf GitHub.

## Lizenz

MIT License
