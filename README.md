# OFX Cleaner — Brazilian Bank Statement Sanitizer


> **Clean and analyze OFX bank statement files**  
> Desktop app built with Python + Tkinter · Trilingual (PT / EN / ES)

---

## The problem this tool solves

Anyone doing personal or business accounting with Brazilian banks knows the situation: you download your bank statement as an `.ofx` file to import into your financial software (GnuCash, Skrooge, Firefly III, etc.) and the totals come out wrong.

The reason is that Brazilian OFX files often contain entries that **are not real transactions** — they are internal bank records that get mixed in with actual movements:

| Spurious entry | What it is | Effect on accounting |
|---|---|---|
| `Saldo do dia` | Daily running balance snapshot | Artificially inflates credits |
| `Rende Fácil` | Daily interest on savings account | Duplicates already-accounted earnings |

Removing them manually is tedious and error-prone — you need to know where each `<STMTTRN>` block starts and ends in the raw OFX/SGML format, which most people are not familiar with. **OFX Cleaner** does it automatically.

> **Note:** This tool was developed and tested with Banco do Brasil files, but the underlying issues (spurious balance entries, noisy MEMO fields, field ordering) are common across Brazilian banks. It should work with any standard OFX file.

---

## Features

- **Automatic removal** of configurable spurious entries (`Saldo do dia`, `Rende Fácil`)
- **MEMO field cleaning**: strips date prefixes, bank/branch codes, and redundant suffixes — keeps only the meaningful transaction description
- **Field reordering** for better compatibility with accounting software importers
- **Side-by-side viewer**: original file vs. cleaned file, with color-coded rows (credits in green, debits in red)
- **Interactive spending analysis charts** — available for both the original and the cleaned file:
  - Income vs. Expenses
  - Spending by category (donut chart)
  - Cumulative balance over the month
  - Top 10 largest expenses
  - Daily spending with average line
- **Trilingual interface**: Português · English · Español
- **Global font size control** — adjustable in real time
- **Batch processing**: convert multiple files at once

---

## Screenshots

### Main interface — original file loaded
![Main interface](screenshots/01_main_original_loaded.png)

### After cleaning — side-by-side comparison
![Side-by-side comparison](screenshots/03_side_by_side_comparison.png)

### Conversion summary dialog
![Conversion summary](screenshots/02_conversion_complete.png)

### Spending analysis — original file (includes spurious entries)
![Charts original](screenshots/04_charts_original.png)

### Spending analysis — cleaned file
![Charts converted](screenshots/05_charts_converted.png)

### English interface
![English interface](screenshots/06_english_interface.png)

---

## Requirements

```
Python 3.8+
tkinter       (usually bundled with Python)
matplotlib    (for the charts)
```

Install dependencies:

```bash
pip install -r requirements.txt
```

On Arch / CachyOS / Manjaro:
```bash
sudo pacman -S python-matplotlib tk
```

On Ubuntu / Debian:
```bash
sudo apt install python3-tk python3-matplotlib
```

---

## Usage

```bash
python ofx_cleaner_bb.py
```

1. Click **+ Add** and select one or more `.ofx` files
2. Check the filters you want (**Remove Rende Fácil** and/or **Remove Daily Balance**)
3. Click **Convert**
4. The cleaned file is saved in the same folder as the original, with the suffix `_convertido.ofx`
5. Optionally click **Charts** to analyze spending for the month

---

## About the name

The output file remains `.ofx` — no format conversion happens. The tool **filters and cleans** the file, removing entries that cause calculation errors in accounting software. The name *OFX Cleaner* reflects this more accurately than *Converter*.

---

## Roadmap

- [ ] Support for other Brazilian bank export formats: `.csv`, `.txt`, `.ret`
- [ ] Support for other banks (Itaú, Bradesco, Nubank, Santander) with bank-specific filter rules
- [ ] Extended analysis dashboard: month-over-month comparison, manual categorization, PDF report export
- [ ] Command-line interface (CLI) for use in scripts and automation pipelines
- [ ] Direct integration with Firefly III via API

---

## Project structure

```
ofx-cleaner-bb/
├── ofx_cleaner_bb.py       # Main application (Python + Tkinter)
├── example.ofx             # Sample OFX file (anonymized data)
├── requirements.txt
├── LICENSE
├── README.md
└── screenshots/
    ├── 01_main_original_loaded.png
    ├── 02_conversion_complete.png
    ├── 03_side_by_side_comparison.png
    ├── 04_charts_original.png
    ├── 05_charts_converted.png
    └── 06_english_interface.png
```

---

## Author

**Jahiro Calvet**  
D.Sc. Candidate in Civil Engineering (Computational Geophysics) · COPPE/UFRJ  
[linkedin.com/in/jahirodmc](https://linkedin.com/in/jahirodmc)

---

## License

MIT — free to use, modify, and distribute. See [LICENSE](LICENSE).

---

## 🇧🇷 Contexto

Este programa foi desenvolvido para resolver um problema prático e recorrente na contabilidade pessoal com bancos brasileiros: arquivos OFX baixados pelo internet banking frequentemente contêm entradas internas do banco (`Saldo do dia`, `Rende Fácil`) que distorcem os totais ao importar em softwares como GnuCash, Skrooge ou Firefly III.

Embora o desenvolvimento e os testes tenham sido feitos com arquivos do **Banco do Brasil**, o problema não é exclusivo dele — qualquer banco que inclua registros internos no OFX exportado pode ser afetado. O programa deve funcionar com qualquer arquivo OFX padrão brasileiro.

O arquivo `example.ofx` incluído no repositório contém dados fictícios que reproduzem a estrutura real dos arquivos do BB, incluindo as entradas problemáticas, para fins de demonstração.
