# Bachelorarbeit: Was verraten Metadaten wirklich?

Dieses Repository enthält den Quellcode sowie die anonymisierte Datengrundlage zur empirischen Untersuchung passiver digitaler Spuren (Information Leakage) in öffentlich zugänglichen Unternehmensdokumenten.

## Verzeichnisstruktur
* `metadata_extractor.py`: OSINT-Harvester zur automatisierten Suche und Metadaten-Extraktion via DuckDuckGo-Dorks.
* `datenanalyse.ipynb`: Jupyter Notebook zur Datenbereinigung, statistischen Auswertung und Identifikation von CVE-Schwachstellen mittels `pandas`.
* `anonymisierte_ergebnisse_final.csv`: Der bereinigte Datensatz (personenbezogene Daten wurden ethischen Standards entsprechend maskiert).
* `requirements.txt`: Abhängigkeiten der Python-Umgebung.

## Installation und Ausführung
Das Projekt wurde für die Ausführung in einer isolierten virtuellen Umgebung (z.B. `venv` unter WSL) konzipiert.

1. Abhängigkeiten installieren:
   ```bash
   pip install -r requirements.txt

2. Datenerhebung starten (optional, da Rohdaten vorliegen):
    python metadata_extractor.py

3. Datenanalyse ausführen:
    Starten Sie einen lokalen Jupyter-Server und öffnen Sie die Datei datenanalyse.ipynb.