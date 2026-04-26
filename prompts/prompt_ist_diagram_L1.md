# Prompt — IST-Zustand SAP CX Landschaft (BTP Solution Diagram L1)

> **Quelle:** Bachelorarbeit Abdul Kerim Kaya, Kapitel 4 (Zwischenstand 24.04.2026), Abschnitte 4.1, 4.2 und Tabelle 3 aus 4.3.
> **Detail-Niveau:** L1 (technische Übersicht — Systeme + Protokolle + Datentypen)
> **Zielformat:** draw.io-XML (`.drawio`)

---

```
# Aufgabe
Erstelle ein SAP BTP Solution Diagram (L1-Niveau, Querformat A2)
des IST-Zustands der SAP-CX-Integrationslandschaft bei der Lapp Gruppe.
Das Diagramm muss alle unten aufgelisteten Systeme, Zonen und
Datenflüsse abbilden. Ausgabeformat: draw.io-XML (.drawio) im
SAP-Fiori-Horizon-Stil mit den offiziellen SAP-Icons.

# Designstandard (zwingend einhalten)
- Stil: SAP BTP Solution Diagram L1, Fiori-Horizon-Farbpalette
- Schriftart: Arial; Bereichstitel 16 px Bold #1D2D3E;
  Systemname 12–14 px Bold #1D2D3E; Beschriftung 10–12 px #556B82
- Areas:
  * SAP Cloud / BTP: Rahmen #0070F2 (1.5 px), Füllung #EBF8FF,
    arcSize 32 (absoluteArcSize=1)
  * On-Premise: Rahmen #475E75 (1.5 px), Füllung #F5F6F7
  * Externe / Non-SAP: Rahmen #475E75 (1.5 px, gestrichelt),
    Füllung #FFFFFF
  * Sub-Areas innerhalb SAP Cloud: Rahmen #0070F2, Füllung #FFFFFF,
    arcSize 16 (absoluteArcSize=1)
- Connectors: endArrow=blockThin, endFill=1, strokeWidth=1.5,
  endSize=4, edgeStyle=orthogonalEdgeStyle, rounded=0
- Pfeillabel-Format: "Protokoll" (fett, 10 px) + Zeilenumbruch +
  Datentyp (regular, 9 px, #556B82)
- BTP-Logo links oben in der SAP-Cloud-Area platzieren

# Architektur-Tiers (drei logische Ebenen)
Die Landschaft ist historisch gewachsen (kein einheitlicher Entwurf,
organische Erweiterung über Jahre). Drei Tiers:

Tier 1 – ERP (führendes System / Single Source of Truth):
- SAP S/4HANA

Tier 2 – Hub- und Router-Systeme (zentrale Verteilstationen):
- SAP Cloud for Customer (C4C) – CRM-Hub für Lead-to-Cash,
  enthält Sales Cloud und Service Cloud
- SAP Customer Data Platform (CDP) – aggregiert Kundendaten
  zu Profilen

Tier 3 – Konsumierende Systeme:
- SAP Commerce Cloud (B2B-Online-Shop) – enthält ZWEI
  Frontend-Cluster: einen öffentlichen Online-Shop und
  ein Partnerportal
- SAP Marketing Cloud – Kampagnenmanagement und Lead-Generierung
- SAP Analytics Cloud – Vertriebsdatenanalysen und Dashboards,
  als Mashups in C4C eingebettet
- SAP BW/4HANA – Data Warehouse für historische Daten und Reports

# Externe Systeme (Non-SAP, separate Zone)
- Step (PIM) – Produktdatenmanagement, liefert dateibasiert über
  Azure Blob Storage
- Azure Blob Storage – Cloud-Speicher als Zwischenspeicher
- Revenue Grid – Outlook-Synchronisation (E-Mails, Kalender,
  Kontakte) mit C4C; ermöglicht Anlage von Opportunities und
  Terminsynchronisation
- Payment Gateways – Zahlungsverkehr für Commerce
- DAM (Digital Asset Management) – Bilder und technische Datenblätter
- NICE – Handelsregister-ID-Validierung bei Kundenregistrierung
- Microsoft Outlook – Quelle der Mail-/Kalenderdaten für
  Revenue Grid

# Integrationsschicht (BTP-Zone)
- SAP Cloud Platform Integration (CPI) – zentrale Middleware,
  orchestriert sämtliche asynchronen Integrationen, arbeitet
  nach dem Pipeline-Pattern (Sender → Mapping → Empfänger),
  Datenformate überwiegend XML und JSON, enthält eine Vielzahl
  von iFlows
- SAP PI/PO – Legacy-Middleware (in Migration auf CPI), aktive
  Legacy-iFlows existieren weiterhin → ALS „Legacy" markieren
  (oranger gestrichelter Rahmen #C35500)
- Hinweis als kleine Annotation neben CPI: „parallel auch Azure
  Blob Storage, FTP/SFTP und direkte REST-API-Aufrufe im Einsatz"

# Eingesetzte Protokolle (für Pfeilbeschriftung verwenden)
OData, REST, SOAP, iDoc, Function Calls (FC),
Data Replication Framework (DRF), iFlows (CPI),
Batch/ETL (Analytik), XML-Dateitransfer (PIM-Strecke)

# Datenflüsse (vollständige Liste, alle als Pfeile zeichnen)

A) Stammdaten-Replikation (zentralster Fluss, unidirektional)
   1. S/4HANA → CPI → C4C
      Label: "OData / iDoc — Business Partner, Kunden, Kontakte,
      Angebote, Aufträge, Preise, Zahlungsziele"
   2. S/4HANA → CPI → CDP
      Label: "REST — Kundendaten zur Profilanreicherung"
   Hinweis: Fluss ist im Wesentlichen unidirektional vom
   ERP-System ausgehend; aus C4C wird kaum etwas in S/4HANA
   zurückgeschrieben.

B) Produktdaten-Merge (komplexer Pfad, zwei Quellen)
   3. S/4HANA → CPI → Commerce Cloud
      Label: "iDoc / CPI — Produktstammdaten, Logistikdaten"
   4. Step (PIM) → Azure Blob Storage
      Label: "XML-Export — Produktdaten"
   5. Azure Blob Storage → CPI → Commerce Cloud
      Label: "Dateibasiert / REST — PIM-Produktdaten"
   Hinweis (Annotation am Commerce-Cluster): „Beide Datenströme
   werden zu einem konsolidierten Produktkatalog zusammengeführt."

C) Bidirektionale CRM-Marketing-Integration
   6. C4C ↔ Marketing Cloud (über CPI)
      Label (bidirektional): "OData / REST — Business Partner,
      Kontakte, Leads (bidirektional); Kampagnenergebnisse +
      neue Leads von Marketing Cloud zurück an C4C"
   7. CDP → Marketing Cloud (über CPI)
      Label: "REST — angereicherte Profile, Whitepaper-Downloads,
      Subscription-Daten"

D) Bestellprozess (Return Flow, geschäftskritisch)
   8. Commerce Cloud → CPI → S/4HANA
      Label: "REST / iDoc — Bestellungen, User-Daten"
      Hinweis: „löst Auftragsverarbeitung im ERP aus"

E) Analytik-Integration
   9. S/4HANA → BW/4HANA
      Label: "Batch-ETL — Vertriebsmetriken, analytische Daten"
      Frequenz: monatlich (Pfeil gestrichelt darstellen)
   10. SAP Analytics Cloud → C4C
       Label: "Mashup (iFrame) — Dashboards"
       (gestrichelt, da Embedding/asynchron)

F) Externe Anbindungen Commerce Cloud
   11. Commerce Cloud ↔ Payment Gateways
       Label: "REST — Zahlungsverkehr"
   12. Commerce Cloud → DAM
       Label: "Bilder, technische Datenblätter"
   13. Commerce Cloud ↔ NICE
       Label: "REST — Handelsregister-ID-Validierung"

G) CRM-Externe Anbindung
   14. C4C ↔ Revenue Grid
       Label: "Sync — E-Mails, Kalender, Kontakte, Opportunities"
   15. Revenue Grid ↔ Microsoft Outlook
       Label: "Outlook-Sync"

H) Legacy-Strecke (Migration läuft)
   16. S/4HANA ↔ PI/PO (gestrichelt, oranger Pfeil #C35500)
       Label: "Legacy-iFlows (in Migration auf CPI)"

# Monitoring-Overlay (optional, als kleine Icons an den jeweiligen
# Systemen, gemäß Tabelle 3 der Arbeit)
- CPI: „CPI Monitoring", „CPI-Helper" (Tracing/Monitoring im iFlow)
- Marketing Cloud: „Inbound/Outbound-Monitoring"
- CDP: „Inbound/Outbound nach Quellsystem und Datentyp"
- C4C: „Manuelle CRM-Datenprüfung"
- Commerce Cloud: „Dynatrace" (Performance) + „OpenSearch"
  (JSON-Logs)
- Übergreifend (kleine Box am Diagrammrand): „Zabbix"
  (Health Checks), „SAP For Me Portal" (Nutzungsmetriken),
  „Health-Check-Monitoring" (Uptime-Prüfung)

# Layoutvorgaben
- Querformat A2 oder Custom 3300×2340 px
- Drei Hauptzonen (von oben nach unten ODER nebeneinander):
  * On-Premise (S/4HANA, BW/4HANA, PI/PO)
  * BTP / SAP Cloud (CPI; darin oder daneben Sub-Areas:
    „CRM & Customer Engagement" mit C4C, CDP, Marketing Cloud;
    „Commerce" mit Commerce Cloud + 2 Frontend-Sub-Areas;
    „Analytics" mit Analytics Cloud)
  * Externe / Non-SAP (Step, Azure Blob, Revenue Grid, Payment,
    DAM, NICE, Outlook)
- CPI zentral platzieren — fast alle Integrationen laufen über CPI
- Commerce Cloud als größere Area mit zwei sichtbaren
  Sub-Containern für „Public Shop" und „Partnerportal"
- Pfeilkreuzungen minimieren, orthogonales Routing verwenden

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
- Outlook: „Message Non-SAP Size M" (grau)
- Dynatrace: „Alert Non-SAP Size M"
- OpenSearch: „Detail-View Non-SAP Size M"

# Legende (oben rechts, weiße Box mit grauem Rahmen)
- Blaues Rechteck → SAP Cloud / BTP
- Graues Rechteck (gefüllt) → On-Premise
- Graues Rechteck (gestrichelt) → Externe / Non-SAP
- Durchgezogener Pfeil → synchroner / asynchroner Standardfluss
- Gestrichelter Pfeil → Batch-/Periodischer Fluss
- Orangefarbener gestrichelter Rahmen → Legacy (in Migration)

# Wichtige inhaltliche Vorgaben (NICHT abweichen)
- Es gibt KEIN zentrales API-Management im Diagramm darstellen
  (in der Arbeit nicht als eingesetztes System genannt)
- Es gibt KEINEN expliziten externen E-Mail-Provider darstellen
  (in der Arbeit nicht namentlich erwähnt)
- Die Stammdaten-Replikation läuft S/4HANA → C4C/CDP, NICHT
  direkt in Marketing Cloud oder Commerce Cloud
- Marketing Cloud bezieht ihre BP-Daten ausschließlich über
  C4C und CDP
- Analytics Cloud ist NICHT eigenständig sichtbar, sondern
  per Mashup in C4C eingebettet — zeichne sie trotzdem als
  eigenes System mit Mashup-Pfeil zu C4C
- Das DAM liefert über ein CDN, dies kann implizit dargestellt
  oder weggelassen werden
- PI/PO und CPI laufen aktuell parallel — beide darstellen,
  PI/PO als Legacy markieren
```
