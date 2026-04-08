"""
Modul zur automatisierten PDF-Suche und Metadaten-Extraktion.
Dient der empirischen Datenerhebung für die Analyse öffentlich zugänglicher Unternehmensdokumente.
"""

import os
import csv
import time
import random
import requests
from ddgs import DDGS
from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError

OUTPUT_CSV = 'metadata_results.csv'
TEMP_PDF = 'temp_download.pdf'

def search_ddg_for_pdfs(dork_query, max_results=20):
    """
    Führt eine Suchanfrage über DuckDuckGo aus und extrahiert direkte PDF-URLs.
    """
    pdf_urls = []
    print(f"[*] Sende Suchanfrage: {dork_query}")
    
    try:
        # Nutzung eines Context Managers zur sicheren Verwaltung der Netzwerksitzung
        with DDGS() as ddgs:
            results = ddgs.text(dork_query, max_results=max_results)
            
            for r in results:
                url = r.get('href', '')
                
                # Bereinigung temporärer Sitzungsdaten durch Entfernung von URL-Parametern
                clean_url = url.split('?')[0]
                
                # Validierung des Dateiformats und Ausschluss von Duplikaten
                if clean_url.lower().endswith('.pdf') and clean_url not in pdf_urls:
                    pdf_urls.append(clean_url)
                    print(f"  [+] URL identifiziert: {clean_url[:70]}...")
                    
    except Exception as e:
        # Abfangen von Verbindungsabbrüchen zur Aufrechterhaltung der Ausführungslogik
        print(f"[-] Fehler bei der Suchanfrage: {e}")
        
    return pdf_urls

def download_pdf(url, save_path):
    """
    Lädt die PDF-Datei über HTTP-GET herunter und speichert diese binär.
    """
    try:
        # Modifikation des HTTP-Headers zur Simulation eines regulären Web-Clients
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Erzwingung des binären Schreibmodus zur Erhaltung der internen Dateistruktur
        with open(save_path, 'wb') as f:
            f.write(response.content)
        return True
        
    except Exception as e:
        print(f"[-] Download-Fehler: {e}")
        return False

def extract_metadata(pdf_path):
    """
    Extrahiert das Document Information Dictionary aus der lokalen PDF-Datei.
    Fehlende Attribute werden durch 'N/A' substituiert.
    """
    extracted_data = {
        'Author': 'N/A', 'Creator': 'N/A', 'Producer': 'N/A', 
        'CreationDate': 'N/A', 'ModDate': 'N/A'
    }
    try:
        reader = PdfReader(pdf_path)
        meta = reader.metadata
        
        # Verifikation, ob die Dateistruktur ein Informationsverzeichnis aufweist
        if meta:
            extracted_data['Author'] = meta.get('/Author', 'N/A')
            extracted_data['Creator'] = meta.get('/Creator', 'N/A')
            extracted_data['Producer'] = meta.get('/Producer', 'N/A')
            extracted_data['CreationDate'] = meta.get('/CreationDate', 'N/A')
            extracted_data['ModDate'] = meta.get('/ModDate', 'N/A')
            
    except PdfReadError:
        # Fehlerbehandlung für passwortgeschützte oder strukturell korrumpierte Dokumente
        print("[-] Extraktionsfehler: PDF unlesbar oder beschädigt.")
    except Exception as e:
        print(f"[-] Unerwarteter Extraktionsfehler: {e}")
        
    return extracted_data

def save_to_csv(data_row, filename):
    """
    Speichert den Datensatz als neue Zeile in der spezifizierten CSV-Datei.
    """
    file_exists = os.path.isfile(filename)
    
    # Definition der Datenstruktur für die spätere relationale Auswertung
    headers = ['Category', 'URL', 'Author', 'Creator', 'Producer', 'CreationDate', 'ModDate']
    
    with open(filename, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        
        # Initialisierung der Kopfzeile bei erstmaliger Dateierstellung
        if not file_exists:
            writer.writeheader()
            
        writer.writerow(data_row)

def main():
    """
    Steuert die automatisierte Pipeline zur Datenerhebung mittels definierter Suchparameter.
    Implementiert notwendige Verzögerungen zur Einhaltung von Netzwerk-Restriktionen.
    """
    print("[*] Initialisiere Datenerhebung...")
    
    # Die Segmentierung in atomare Suchanfragen verhindert die Auslösung 
    # serverseitiger Anti-Spam-Mechanismen durch überlange logische Disjunktionen.
    dork_queries = {
        "IT-Infrastruktur": [
            'filetype:pdf site:de "Netzwerkplan"',
            'filetype:pdf site:de "Serverkonfiguration"',
            'filetype:pdf site:de "network map"',
            'filetype:pdf site:de "network topology"',
            'filetype:pdf site:de "Firewall Konfiguration"',
            'filetype:pdf site:de "IP-Adressplan"',
            'filetype:pdf site:de "Systemarchitektur"',
            'filetype:pdf site:de "VLAN Struktur"'
        ],
        "Verwaltung": [
            'filetype:pdf site:de "streng vertraulich"',
            'filetype:pdf site:de "nur für den internen Dienstgebrauch"',
            'filetype:pdf site:de "confidential"',
            'filetype:pdf site:de "internal use only"',
            'filetype:pdf site:de "nicht zur Veröffentlichung bestimmt"',
            'filetype:pdf site:de "Verschlusssache"',
            'filetype:pdf site:de "Geheimhaltungsvereinbarung"',
            'filetype:pdf site:de "Betriebsgeheimnis"'
        ],
        "Social-Engineering": [
            'filetype:pdf site:de "Organigramm"',
            'filetype:pdf site:de "Telefonliste"',
            'filetype:pdf site:de "employee directory"',
            'filetype:pdf site:de "interne Ansprechpartner"',
            'filetype:pdf site:de "Mitarbeiterverzeichnis"',
            'filetype:pdf site:de "Notfallkontakte"',
            'filetype:pdf site:de "Alarmierungsplan"'
        ]
    }
    
    categories = list(dork_queries.keys())
    
    # Iteration über die primären Themengebiete
    for i, category in enumerate(categories):
        dork_list = dork_queries[category]
        print(f"\n[*] Kategorie: {category}")
        
        # Sequenzielle Ausführung der spezifischen Suchparameter der jeweiligen Kategorie
        for current_dork in dork_list:
            print(f"  [*] Query: {current_dork}")
            
            # Abfrage der Suchmaschine mit Limitierung zur Einhaltung von API-Restriktionen
            dynamic_urls = search_ddg_for_pdfs(current_dork, max_results=40)
            
            if not dynamic_urls:
                continue
                
            # Iteration über die extrahierten Hyperlinks zur physischen Dateibeschaffung
            for url in dynamic_urls:
                if download_pdf(url, TEMP_PDF):
                    # Extraktion und Speicherung der intakten Metadaten
                    metadata = extract_metadata(TEMP_PDF)
                    csv_row = {'Category': category, 'URL': url}
                    csv_row.update(metadata)
                    
                    save_to_csv(csv_row, OUTPUT_CSV)
                    print(f"    [+] Erfasst: {url[:60]}...")
                    
                    # Unmittelbare Löschung des temporären Dateiobjekts zur Ressourcenschonung
                    if os.path.exists(TEMP_PDF):
                        os.remove(TEMP_PDF)
                        
                    # Implementierung von stochastischen Verzögerungen auf Dateiebene
                    # zur Simulation menschlicher Interaktionsmuster
                    time.sleep(random.uniform(2.5, 5.5))
            
            # Verzögerung zwischen den isolierten Suchabfragen
            time.sleep(random.uniform(5.0, 10.0))
            
        # Erweiterte Verzögerung nach Abschluss einer Themenkategorie zur Vermeidung von Rate-Limiting
        if i < len(categories) - 1:
            time.sleep(random.uniform(15.0, 30.0))
            
    print(f"\n[*] Datenerhebung abgeschlossen. Resultate in {OUTPUT_CSV} gesichert.")

# Sicherstellung einer sauberen Kapselung für potenzielle modulare Importe
if __name__ == "__main__":
    main()