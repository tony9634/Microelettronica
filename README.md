# SADT - Struttura e Documentazione Scientifica

Questo repository contiene un documento LaTeX completo e strutturato che copre argomenti di fisica avanzata, risonanza magnetica (MRI) e imaging medicale (PET).

## 📚 Descrizione del Progetto

Il progetto SADT è una tesi scientifica articolata in 24 capitoli che affronta:

- **Fondamenti Fisici** (Capitoli 1-5): Meccanica, Relatività, Elettromagnetismo, Meccanica Quantistica, Meccanica Statistica
- **Introduzione alla MRI** (Capitoli 6-9): Principi di base, segnali, gradienti, e acquisizione 2D
- **Ricerca 3D e Segnali** (Capitoli 10-14): Tecniche avanzate di acquisizione, fast imaging, imaging funzionale
- **Hardware e Circuiti** (Capitoli 15-19): Componenti fisici, rivelatori, PTM, circuiti
- **Imaging PET e Avanzato** (Capitoli 20-24): Elaborazione dati, imaging PET, dual energy, visualizzazione

## 📁 Struttura del Repository

'''
Sadt/
├── Capitoli/                  # Capitoli principali del documento
│   ├── 1_Meccanica.tex
│   ├── 2_Relatività.tex
│   ├── ...
│   └── 24_VisualImm.tex
├── Data/                      # File di dati e tabelle
├── Image/                     # Immagini organizzate per capitolo
│   ├── 1_Meccanica/
│   ├── 2_Relatività/
│   └── ...
├── media/                     # Media files (immagini, figure)
│   ├── 1_Meccanica/
│   ├── 2_Relatività/
│   └── ...
├── OriginalDoc/              # Documentazione originale di riferimento
├── Script/                   # Script di preprocessing e utilità
├── ScriptImage/              # Script per generare/elaborare immagini
├── output/                   # Output compilati
├── main.tex                  # File principale
├── Copertina.tex             # Copertina del documento
└── bibliografia.bib          # Riferimenti bibliografici

## 🚀 Come Compilare il Documento

### Prerequisiti
- **LaTeX Distribution**: TexLive o MikTeX
- **latexmk**: Per compilation automatica

### Compilazione

bash
# Compila il documento principale
latexmk -pdf main.tex

# Oppure con pulizia preliminare
latexmk -C && latexmk -pdf main.tex

# Visualizza il PDF risultante
open main.pdf


### File Output Principali
- 'main.pdf' - Documento completo compilato
- 'main.aux', 'main.bbl' - File di ausilio TeX
- '.toc' - Tabella dei contenuti
- '.mtc*' - Tabelle minitoc per sezioni

## 📖 Capitoli Disponibili

| # | Titolo | Argomento Principale |
|---|--------|----------------------|
| 1 | Meccanica | Fondamenti di meccanica classica |
| 2 | Relatività | Relatività speciale e generale |
| 3 | Elettromagnetismo | Teoria elettromagnetica di Maxwell |
| 4 | Quantistica | Meccanica quantistica |
| 5 | Meccanica Statistica | Ensemble e distribuzioni |
| 6 | Introduzione MRI | Principi base della risonanza magnetica |
| 7 | Segnali MRI | Generazione e processamento segnali |
| 8 | Gradienti | Sistemi di gradienti magnetici |
| 9 | Ricerca 2D | Acquisizione e ricostruzione 2D |
| 10 | Ricerca 3D | Tecniche di acquisizione volumetriche |
| 11 | SNR | Rapporto segnale-rumore |
| 12 | Fat Suppression | Soppressione del segnale adiposo |
| 13 | Fast Imaging | Tecniche di imaging veloce |
| 14 | Functional Imaging | Imaging funzionale MRI |
| 15 | Hardware MRI | Componenti hardware MRI |
| 16 | Principi Fisici | Fondamenti fisici avanzati |
| 17 | Rivelatori | Sistemi di rivelazione |
| 18 | PTM | Tecnologie e metodi |
| 19 | Circuiti | Circuiti di controllo e acquisizione |
| 20 | Elaborazione Dati | Processamento segnali e dati |
| 21 | Imaging PET | Positron Emission Tomography |
| 22 | Prestazioni PET | Metriche di performance PET |
| 23 | Dual Energy | Acquisizione dual-energy |
| 24 | Visualizzazione | Tecniche di visualizzazione imaging |

## 📚 Riferimenti Bibliografici

I riferimenti bibliografici sono gestiti tramite BibTeX nel file 'bibliografia.bib'. Per aggiungere nuovi riferimenti:

1. Aggiungi l'entry in 'bibliografia.bib'
2. Cita nel testo usando '\cite{chiave_riferimento}'
3. Ricompila il documento

## 📝 Organizzazione Contenuti

### Cartella Capitoli
Contiene i 24 file LaTeX dei capitoli principali. Ogni capitolo è un file '.tex' separato per facilitare il lavoro modulare.

### Cartella Image
Contiene le immagini originali organizzate per capitolo. Utilizzare questa cartella per mantenere la struttura ordinata.

### Cartella media
Contiene le risorse multimediali elaborati (immagini processate, figure generate). Ogni capitolo ha una sottocartella dedicata.

### Cartella Data
Contiene dati tabulari e file di dati utilizzati nel documento:
- '7_MRISignal_Rifoc.tex' - Dati sul segnale MRI (refocusing)
- '7_MRISignal_SpinEcho.tex' - Dati sul segnale spin-echo

### Cartella Script
Contiene script Python o di utilità per preprocessamento, conversione dati, e automazione.

### Cartella ScriptImage
Contiene script dedicati alla generazione e elaborazione di immagini (Matplotlib, Tikz, ecc.).

## 📄 Licenza

Questo progetto è distribuito sotto la licenza **Creative Commons Attribution 4.0 International (CC BY 4.0)**. 

Puoi:
- ✅ Usare, modificare e distribuire il materiale
- ✅ Scopi commerciali

Devi:
- 📌 Attribuire il credito appropriato
- 📌 Indicare le modifiche apportate
- 📌 Includere link alla licenza

Vedi il file 'LICENSE' per i dettagli completi.

## 🔧 Requisiti Tecnici

- **LaTeX**: TexLive 2020+ o MikTeX 2020+
- **Python**: Per script di supporto (facoltativo)
- **GraphicX**: Package per inclusione immagini
- **Minitoc**: Package per tabelle dei contenuti per capitolo
- **Biblatex/BibTeX**: Per gestione riferimenti

## 📧 Autore

**Tony9634**

Per domande, suggerimenti o segnalazioni di errori, contatta il mantenitore del repository.

## 🎯 Come Contribuire

Se desideri contribuire al progetto:

1. Crea un fork del repository
2. Crea un branch per la tua feature ('git checkout -b feature/AmazingFeature')
3. Commit le tue modifiche ('git commit -m 'Add some AmazingFeature'')
4. Push al branch ('git push origin feature/AmazingFeature')
5. Apri una Pull Request

## 📌 Note Importanti

- Mantenere la struttura modulare dei capitoli
- Usare commenti chiari nel codice LaTeX
- Aggiornare la documentazione quando si aggiungono sezioni
- Testare la compilazione prima di pushare
- Mantenere coerenza stilistica tra i capitoli

---

*Ultimo aggiornamento: Aprile 2026*
