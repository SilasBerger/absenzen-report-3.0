# Absenzen-Report 3.0
Evento Absenzen Report Analyzer.

## Setup
```sh
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Werte in .env anpassen
```

## Evento Absenzen-Zusammenzug exportieren
1. https://evt.apps.be.ch
2. Absenzen -> Absenzen auswerten
3. Filter für Klasse setzen
4. Auswertung der Absenzen – Export

## Absenzen-Report generieren
1. Heruntergeladenen Absenzen-Report im Downloads-Ordner belassen
2. `generate-report.py` ausführen
3. Den angezeigten Output-Ordner öffnen