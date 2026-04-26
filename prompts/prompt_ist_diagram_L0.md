# Prompt — IST-Zustand SAP CX Landschaft (BTP Solution Diagram L0)

> **Quelle:** Bachelorarbeit Abdul Kerim Kaya, Kapitel 4 (Zwischenstand 24.04.2026), Abschnitte 4.1 und 4.2.
> **Detail-Niveau:** L0 (Executive Overview — nur Bausteine + grobe Datenflüsse, KEINE Protokolle, KEINE Datentypen, KEINE Monitoring-Tools)
> **Zielformat:** draw.io-XML (`.drawio`)

---

```
# Aufgabe
Erstelle ein SAP BTP Solution Diagram (L0-Niveau, Executive Overview)
des IST-Zustands der SAP-CX-Integrationslandschaft bei der Lapp Gruppe.
Querformat A3. Ausgabeformat: draw.io-XML (.drawio) im
SAP-Fiori-Horizon-Stil mit den offiziellen SAP-Icons.

# Was L0 bedeutet (zwingend einhalten)
- Reine Bausteinsicht für Management/Stakeholder
- Nur Systemkästen mit Icon und Name
- KEINE Protokollangaben auf Pfeilen
- KEINE Datentypen auf Pfeilen
- KEINE Frequenzangaben
- KEINE Monitoring-Tools
- KEINE Sub-Cluster (Marketing Cloud, Commerce Frontends usw.
  bleiben einfache Boxen)
- Pfeile nur als grobe Richtungspfeile (durchgezogen oder
  gestrichelt für Batch/Legacy) — ohne Beschriftung
- Maximal eine Zeile Beschriftung pro System (Name + ggf.
  ein knapper Rollen-Hinweis wie „ERP" oder „CRM-Hub")

# Designstandard
- Stil: SAP BTP Solution Diagram L0, Fiori-Horizon-Farbpalette
- Schriftart: Arial; Bereichstitel 16 px Bold #1D2D3E;
  Systemname 12–14 px Bold #1D2D3E
- Areas:
  * SAP Cloud / BTP: Rahmen #0070F2 (1.5 px), Füllung #EBF8FF
  * On-Premise: Rahmen #475E75 (1.5 px), Füllung #F5F6F7
  * Externe / Non-SAP: Rahmen #475E75 (1.5 px, gestrichelt),
    Füllung #FFFFFF
- Connectors: endArrow=blockThin, endFill=1, strokeWidth=1.5,
  endSize=4, edgeStyle=orthogonalEdgeStyle
- BTP-Logo links oben in der SAP-Cloud-Area platzieren

# Drei Zonen (von oben nach unten ODER nebeneinander)

Zone 1 — On-Premise (Rahmen grau, gefüllt #F5F6F7):
- SAP S/4HANA          (Label-Zusatz: „ERP — Single Source of Truth")
- SAP BW/4HANA         (Label-Zusatz: „Data Warehouse")
- SAP PI/PO            (Label-Zusatz: „Legacy-Middleware",
                        oranger gestrichelter Rahmen #C35500)

Zone 2 — SAP Cloud / BTP (Rahmen blau, Füllung #EBF8FF):
- SAP CPI              (Label-Zusatz: „Middleware",
                        zentral platzieren — alles läuft über CPI)
- SAP Cloud for Customer (C4C)   (Label-Zusatz: „CRM-Hub")
- SAP Customer Data Platform (CDP)
- SAP Commerce Cloud   (Label-Zusatz: „B2B-Shop")
- SAP Marketing Cloud  (Label-Zusatz: „Kampagnen / Leads")
- SAP Analytics Cloud  (Label-Zusatz: „Dashboards")

Zone 3 — Externe / Non-SAP (Rahmen grau gestrichelt):
- Step (PIM)
- Azure Blob Storage
- Revenue Grid
- Payment Gateways
- DAM
- NICE

# Datenflüsse auf L0 (nur Richtung, keine Beschriftung)

Stammdaten-Achse:
1. S/4HANA  →  CPI
2. CPI      →  C4C
3. CPI      →  CDP

CRM-Marketing-Achse:
4. C4C  ↔  Marketing Cloud
5. CDP  →  Marketing Cloud

Commerce-Achse:
6. CPI            →  Commerce Cloud
7. Commerce Cloud →  S/4HANA   (Bestellungen zurück, über CPI)
8. Step (PIM)     →  Azure Blob Storage
9. Azure Blob     →  Commerce Cloud   (über CPI)

Externe Anbindungen Commerce:
10. Commerce Cloud ↔ Payment Gateways
11. Commerce Cloud → DAM
12. Commerce Cloud ↔ NICE

CRM-Extern:
13. C4C ↔ Revenue Grid

Analytik (gestrichelt = Batch):
14. S/4HANA          →  BW/4HANA
15. Analytics Cloud  →  C4C

Legacy (oranger, gestrichelter Pfeil #C35500):
16. S/4HANA  ↔  PI/PO

# Layoutvorgaben
- Querformat A3 (kompakter als L1)
- CPI zentral in der SAP-Cloud-Zone
- Pfeilkreuzungen minimieren
- Möglichst wenig Whitespace verschwenden — L0 darf dichter sein

# Icon-Zuordnung (aus den offiziellen SAP-Libraries)
- S/4HANA, BW/4HANA: „On-Premise SAP Size M" (blau)
- PI/PO: „On-Premise Highlight Size M" (orange = Legacy)
- CPI: btp-service-icon „cloud-integration_sd" (32134)
- Analytics Cloud: btp-service-icon „sap-analytics-cloud_sd"
- C4C, CDP, Marketing Cloud: „Cloud SAP Size M" (blau)
- Commerce Cloud: „Web SAP Size M" (blau)
- Step, DAM: „Documents Non-SAP Size M" (grau)
- Azure Blob: „Cloud Non-SAP Size M" (grau)
- Revenue Grid: „Synchronize Non-SAP Size M" (grau)
- Payment Gateways: „Link Non-SAP Size M" (grau)
- NICE: „Inspect Non-SAP Size M" (grau)

# Legende (klein, oben rechts)
- Blaues Rechteck → SAP Cloud / BTP
- Graues Rechteck (gefüllt) → On-Premise
- Graues Rechteck (gestrichelt) → Externe / Non-SAP
- Durchgezogener Pfeil → Standardfluss
- Gestrichelter Pfeil → Batch / Asynchron
- Orangefarbene Markierung → Legacy (in Migration)

# Wichtige inhaltliche Vorgaben (NICHT abweichen)
- KEIN API-Management darstellen (in der Arbeit nicht als
  eingesetztes System genannt)
- KEINEN externen E-Mail-Provider darstellen (in der Arbeit
  nicht namentlich erwähnt)
- KEINE Monitoring-Tools darstellen (Dynatrace, OpenSearch,
  Zabbix usw. gehören nicht in L0)
- Stammdaten-Replikation läuft S/4HANA → C4C/CDP — Marketing
  Cloud bekommt BP nur über C4C und CDP, nicht direkt
- Analytics Cloud erscheint als eigene Box, ist aber inhaltlich
  per Mashup in C4C eingebettet
- PI/PO und CPI laufen parallel — beide darstellen,
  PI/PO als Legacy markieren
- Microsoft Outlook KANN auf L0 weggelassen werden
  (Revenue Grid reicht als Repräsentant der Outlook-Anbindung)
```
