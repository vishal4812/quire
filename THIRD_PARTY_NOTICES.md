# Third-party notices

Quire's own code, documents and sample manuscript are released under the MIT licence (see [LICENSE](LICENSE)).
The sample manuscript, *The Night Ferry Songbook*, including its songs, is original fictional text written for this project.

This repository does **not** include any third-party fonts, documents or generated PDFs. The scripts use the following
when they are installed on the machine that runs them:

| Component | Used for | Licence | Included here |
| --- | --- | --- | --- |
| TeX Gyre Pagella (font) | Body font in the spike renderers and page images | GUST Font License (a free licence) | No. Loaded from the local TeX installation |
| python-docx | Writing and reading the sample DOCX | MIT | No (pip package) |
| ReportLab | PDF drawing in the spike | BSD | No (pip package) |
| fontTools | Font metrics and conversion | MIT | No (pip package) |
| pdfplumber, pypdf | PDF inspection | MIT, BSD | No (pip packages) |
| Pillow | Page images | MIT-CMU (HPND) | No (pip package) |
| XeLaTeX / TeX Live | Baseline renderer in the engine comparison only | Various free licences | No |

`spike/results/` keeps only `comparison.json`. The comparison PDFs embed the font and are rebuilt locally with
`python3 spike/compare.py`; they are not committed.
