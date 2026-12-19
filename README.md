# Finance RAG — Group 103

A Streamlit application for indexing financial reports, speeches, text files, and
images; retrieving evidence from a persistent Chroma vector database; and generating
answers grounded in retrieved passages.

## Features

- Bulk upload of PDF, TXT, PNG, and JPG/JPEG documents.
- Per-page PDF text extraction with OCR fallback for scanned pages; Tesseract OCR
  for standalone images.
- Two independently queryable chunking indexes: fixed-size and recursive boundary
  splitting.
- Sentence-transformer embeddings in persistent Chroma collections using cosine
  distance.
- Source file, page/image reference, exact retrieved text, similarity, and chunk ID
  displayed with each answer.
- JSON and CSV export of Q&A, retrieval/generation timings, similarity scores, and
  chunk IDs.
- Uploading additional files updates the index without rebuilding existing records;
  unchanged files already in both indexes are skipped, while changed contents are
  reindexed in place.

## Run locally

1. Install Python 3.10–3.13 (the assignment environment's Python 3.12 is suitable).
2. Install Tesseract OCR and make its executable available on `PATH`.
   - Windows: install the UB Mannheim Tesseract package.
   - macOS: `brew install tesseract`
   - Ubuntu/Debian: `sudo apt install tesseract-ocr`
   - If Tesseract is not on `PATH`, set `TESSERACT_CMD` in `.env` to the
     executable path (for example, `C:/Program Files/Tesseract-OCR/tesseract.exe`).
3. From this project directory, create and activate a virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

4. Configure an OpenAI-compatible chat-completions endpoint. Copy `.env.example`
   to `.env` and set values there. For local Ollama:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` with the Ollama URL, API key, and model name. For a hosted endpoint,
   replace these with the values provided by that service. Add your optional
   Hugging Face token as `HF_TOKEN` to avoid anonymous download rate limits. Never
   commit `.env`; the application loads it automatically, while environment
   variables already set in the shell take precedence.

5. Start the interface:

   ```powershell
   streamlit run app.py
   ```

6. Upload documents in the sidebar, choose **Index uploaded files**, choose a
   chunking strategy and top-k, then ask a question. **Index bundled sample
   dataset** loads the included `data/` corpus recursively.

The embedding model (`BAAI/bge-small-en-v1.5`) is downloaded by
`sentence-transformers` on first indexing or querying. The first run therefore
requires network access to the model repository. The persistent Chroma database is
stored in `storage/chroma_db/`.

## Project layout

- `app.py` contains the Streamlit interface.
- `src/` separates parsing, OCR, chunking, embeddings, vector storage, ingestion,
  retrieval, and generation.
- `rag.py` remains as a compatibility facade for existing imports.
- `data/` groups the sample corpus under `pdf/long_reports/`,
  `pdf/short_reports/`, `text/`, and `images/`.
- `storage/chroma_db/` contains the persistent local index.
- `deliverables/` contains the assignment reports.

## Dataset inventory

The checked-in sample corpus contains 13 files, about 14.5 MB total:

| Format | Count | Contents |
|---|---:|---|
| PDF | 7 | Two long RBI reports (171 and 318 pages) and five shorter PDFs (1, 2, 8, 1, and 5 pages). |
| TXT | 3 | RBI-related speech text files. |
| PNG | 3 | Financial charts/infographics for OCR ingestion. |

The two long reports are `Financial_Stability_Report_June_2025.pdf` and
`RBI_Annual_Report_2024_25.pdf` in `data/pdf/long_reports/`. The supplied corpus is
the reproducible baseline; keep files in their corresponding `data/` subfolders or
upload equivalent finance-domain materials through the UI. For newly sourced files,
record the originating publication URL and access date alongside the file when
preparing the assignment report. The generic filenames for some short PDFs,
speeches, and charts do not encode original source URLs.

## Indexing and chunking

Both splitters index each extracted PDF page or standalone source independently,
so page boundaries remain attributable. Current defaults are 1,000 characters with
150 characters of overlap. Fixed splitting provides a simple baseline. Recursive
splitting tries paragraph, line, sentence, then whitespace boundaries to reduce
semantic breaks. Both indexes use normalized `BAAI/bge-small-en-v1.5` embeddings
and Chroma's HNSW cosine space. The sidebar lets users query either index with
top-k from 1 to 10.

These settings are an experimental baseline, not a claim that one configuration is
universally optimal. For the report, compare both strategies on the same questions
and judge retrieval relevance, source coverage, OCR quality, latency, and whether
answers are supported by the displayed chunks.

## Tests

With project dependencies installed:

```powershell
python -m unittest discover -s tests -v
```

## Reports and source archive

Assignment deliverables are in `deliverables/`. The source archive omits the local
virtual environment, caches, and generated Chroma database; it includes the code and
sample data needed to rebuild them.

To regenerate the PDFs, install the report-only dependency with
`python -m pip install -r requirements-report.txt`, then run
`python build_reports.py`.
