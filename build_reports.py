"""Build the three assignment PDFs with ReportLab."""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    PageBreak,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "deliverables"
NAVY = colors.HexColor("#18324B")
TEAL = colors.HexColor("#087E8B")
PALE = colors.HexColor("#EAF3F5")
INK = colors.HexColor("#263238")

styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=27,
        leading=33,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceAfter=12,
    )
)
styles.add(
    ParagraphStyle(
        name="ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        leading=18,
        textColor=TEAL,
        alignment=TA_CENTER,
        spaceAfter=10,
    )
)
styles.add(
    ParagraphStyle(
        name="Section",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        textColor=NAVY,
        spaceBefore=12,
        spaceAfter=7,
        keepWithNext=True,
    )
)
styles.add(
    ParagraphStyle(
        name="Subsection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        textColor=TEAL,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True,
    )
)
styles.add(
    ParagraphStyle(
        name="BodySmall",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=INK,
        spaceAfter=6,
    )
)
styles.add(
    ParagraphStyle(
        name="BulletSmall",
        parent=styles["BodySmall"],
        leftIndent=12,
        firstLineIndent=-8,
        bulletIndent=0,
        spaceAfter=3,
    )
)
styles.add(
    ParagraphStyle(
        name="Reference",
        parent=styles["BodySmall"],
        fontSize=8,
        leading=11,
        leftIndent=14,
        firstLineIndent=-14,
        spaceAfter=7,
    )
)
styles.add(
    ParagraphStyle(
        name="TableCell",
        parent=styles["BodySmall"],
        fontSize=8,
        leading=10,
        spaceAfter=1,
    )
)
styles.add(
    ParagraphStyle(
        name="TableHeader",
        parent=styles["TableCell"],
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverLine",
        parent=styles["BodySmall"],
        alignment=TA_CENTER,
        textColor=INK,
    )
)


class ReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename, title):
        super().__init__(
            str(filename),
            pagesize=A4,
            leftMargin=19 * mm,
            rightMargin=19 * mm,
            topMargin=20 * mm,
            bottomMargin=19 * mm,
            title=title,
            author="Group 103",
        )
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="normal",
        )
        self.addPageTemplates(
            [
                PageTemplate(
                    id="standard",
                    frames=frame,
                    onPage=self._draw_chrome,
                )
            ]
        )

    def _draw_chrome(self, canvas, document):
        canvas.saveState()
        width, height = A4
        canvas.setStrokeColor(TEAL)
        canvas.setLineWidth(1)
        canvas.line(19 * mm, height - 14 * mm, width - 19 * mm, height - 14 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(NAVY)
        canvas.drawString(19 * mm, height - 11 * mm, "GROUP 103  |  FINANCE RAG")
        canvas.setFillColor(colors.HexColor("#637381"))
        canvas.drawRightString(
            width - 19 * mm, 11 * mm, f"Page {document.page}"
        )
        canvas.restoreState()


def cover(title, subtitle, kind):
    return [
        Spacer(1, 38 * mm),
        Paragraph(escape(title), styles["ReportTitle"]),
        Paragraph(escape(subtitle), styles["ReportSubtitle"]),
        Spacer(1, 8 * mm),
        Paragraph(f"<b>Group 103</b> | Finance", styles["CoverLine"]),
        Paragraph(escape(kind), styles["CoverLine"]),
        Paragraph("December 2026", styles["CoverLine"]),
        Spacer(1, 18 * mm),
        Paragraph(
            "A reproducible project report prepared from the application source "
            "and the bundled sample corpus.",
            styles["CoverLine"],
        ),
        PageBreak(),
    ]


def heading(text):
    return Paragraph(escape(text), styles["Section"])


def subheading(text):
    return Paragraph(escape(text), styles["Subsection"])


def para(text):
    return Paragraph(text, styles["BodySmall"])


def bullet(text):
    return Paragraph(f"- {text}", styles["BulletSmall"])


def table(rows, widths, header=True):
    cell_rows = [
        [
            Paragraph(
                str(cell),
                styles["TableHeader"] if header and row_index == 0 else styles["TableCell"],
            )
            for cell in row
        ]
        for row_index, row in enumerate(rows)
    ]
    result = Table(cell_rows, colWidths=widths, repeatRows=1 if header else 0)
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C7D3D9")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands.extend(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ]
        )
    result.setStyle(TableStyle(commands))
    return result


def make_task_a():
    story = cover(
        "Multi-Format Naive RAG",
        "Finance document question answering with chunking comparison",
        "Task A | System design, implementation, and experiment protocol",
    )
    story += [
        heading("1. Executive summary"),
        para(
            "This project implements a local, intermediate-level Retrieval-Augmented "
            "Generation (RAG) prototype for financial documents. It accepts PDF, TXT, "
            "PNG, and JPG/JPEG input; extracts text with page-aware PDF parsing and "
            "Tesseract OCR; indexes two alternative chunkings in persistent Chroma; "
            "retrieves semantically similar chunks; and asks an OpenAI-compatible "
            "chat model to answer only from the retrieved evidence. The UI displays "
            "the answer beside source chunks, provenance, cosine similarity, and "
            "chunk IDs."
        ),
        heading("2. Architecture and data flow"),
        table(
            [
                ["Stage", "Implementation"],
                [
                    "Upload",
                    "Streamlit multi-file uploader accepts PDF, TXT, PNG, JPG, and JPEG.",
                ],
                [
                    "Parse",
                    "One page-wise PyMuPDF parser handles short and long PDFs without loading the whole document's page images into memory; short/empty page extraction invokes Tesseract OCR. TXT uses UTF-8. Pillow plus Tesseract OCR handles images.",
                ],
                [
                    "Chunk",
                    "Each page/source is split by both fixed-size and recursive splitters; page/source location is retained.",
                ],
                [
                    "Embed/index",
                    "BAAI/bge-small-en-v1.5 sentence embeddings are L2-normalized and stored in separate Chroma collections with HNSW cosine space.",
                ],
                [
                    "Retrieve/generate",
                    "Query embedding retrieves top-k passages; the OpenAI-compatible LLM receives only retrieved context and is instructed to cite source numbers or abstain.",
                ],
                [
                    "Present/export",
                    "Streamlit renders answer and retrieved evidence side-by-side; users export full session data as JSON or source-level CSV.",
                ],
            ],
            [30 * mm, 137 * mm],
        ),
        heading("3. Curated sample dataset"),
        para(
            "The supplied data/ directory contains 13 files totaling 14,542,630 bytes "
            "(about 14.5 MB). It covers all four mandated formats. Page counts were "
            "measured directly from the provided PDFs; file sizes are the on-disk "
            "sizes in the project directory."
        ),
        table(
            [
                ["Format / role", "Count and measured inventory"],
                [
                    "Long PDFs",
                    "2: Financial_Stability_Report_June_2025.pdf (171 pages; 4,857,036 bytes); RBI_Annual_Report_2024_25.pdf (318 pages; 8,063,355 bytes).",
                ],
                [
                    "Short PDFs",
                    "3 mandate-sized examples: Short_PDF_1.pdf (1 page; 301,754 bytes), Short_PDF_2.pdf (2 pages; 336,490 bytes), and speech_(2).pdf (1 page; 301,754 bytes).",
                ],
                [
                    "Other speech PDFs",
                    "speech_(1).pdf (8 pages; 152,327 bytes) and speech_(3).pdf (5 pages; 331,248 bytes).",
                ],
                [
                    "TXT",
                    "3 speech files: Speech_1.txt (13,221 bytes), Speech_2.txt (2,707 bytes), Speech_3.txt (8,481 bytes).",
                ],
                [
                    "Images",
                    "3 PNG charts/infographics: Chart_1.png (397x397; 46,968 bytes), Chart_2.png (416x247; 32,317 bytes), Chart_3.png (883x687; 94,972 bytes).",
                ],
            ],
            [35 * mm, 132 * mm],
        ),
        para(
            "The corpus is bundled with the source archive, which is the reproducible "
            "baseline. The two long report filenames identify RBI publications; "
            "the short/speech/chart assets use generic filenames, so their original "
            "download URLs are not recoverable from the supplied directory alone. "
            "For additional material, use the RBI publications portal "
            "(https://www.rbi.org.in/) and retain each source URL and retrieval date "
            "in a dataset manifest."
        ),
        heading("4. Local setup and end-to-end use"),
        bullet("Install Python 3.10-3.13, Tesseract OCR, and the dependencies in requirements.txt."),
        bullet("Create a virtual environment and run: python -m pip install -r requirements.txt."),
        bullet("Install Ollama and pull llama3.1:8b, or configure LLM_BASE_URL, LLM_API_KEY, and LLM_MODEL for another OpenAI-compatible endpoint."),
        bullet("From the project directory run: streamlit run app.py."),
        bullet("Click Index bundled sample dataset or upload a batch, select chunking and top-k, submit a finance question, inspect evidence, then export JSON or CSV."),
        para(
            "First indexing/querying downloads BAAI/bge-small-en-v1.5 if it is not "
            "cached. The default Chroma database is stored in storage/chroma_db. "
            "Additional uploads are upserted into the existing indexes; no full rebuild "
            "is required."
        ),
        heading("5. Chunking and retrieval experiment"),
        table(
            [
                ["Parameter", "Chosen value", "Rationale / comparison"],
                [
                    "Strategies",
                    "Fixed-size and recursive",
                    "Provides a controlled baseline comparison on identical documents. Fixed is predictable; recursive prefers paragraph, line, sentence, then whitespace boundaries.",
                ],
                [
                    "Chunk size",
                    "1,000 characters",
                    "A moderate passage size retains local financial facts and context while avoiding very broad retrieval units. It is a character count, not a token count.",
                ],
                [
                    "Overlap",
                    "150 characters (15%)",
                    "Reduces loss when a definition or sentence crosses a boundary. Higher overlap would duplicate evidence and consume index/context budget.",
                ],
                [
                    "Embedding",
                    "BAAI/bge-small-en-v1.5",
                    "Small English retrieval model suited to local inference and finance prose; the query receives the model's retrieval instruction prefix and both sides are normalized.",
                ],
                [
                    "Vector store",
                    "Chroma persistent client",
                    "Simple local persistence, metadata, and incremental upsert fit the assignment scale without a hosted service.",
                ],
                [
                    "Similarity",
                    "Cosine distance in HNSW",
                    "Normalized vectors make angular semantic similarity natural; UI reports 1 - distance as a ranking score, not a calibrated probability.",
                ],
                [
                    "Top-k",
                    "Interactive 1-10, default 4",
                    "Supports an observable precision/context-volume tradeoff. Small k can miss multi-part evidence; large k adds irrelevant passages and prompt load.",
                ],
            ],
            [28 * mm, 37 * mm, 102 * mm],
        ),
        para(
            "Evaluation protocol: keep a fixed question set covering numeric values, "
            "definitions, time comparisons, named entities, image-chart facts, and "
            "unanswerable questions. Run each question against both strategies with "
            "the same top-k; manually label whether a supporting chunk occurs in the "
            "retrieved set, whether all required evidence is present, and whether the "
            "answer/citations are faithful. Compare retrieval/generation latency and "
            "OCR transcription before selecting a default. No numeric accuracy claim "
            "is made without running and recording this protocol."
        ),
        heading("6. Grounding, citations, and exported logs"),
        para(
            "The generation prompt instructs the model to answer only from retrieved "
            "context, cite every factual sentence using the displayed source number, "
            "treat retrieved passages as data rather than instructions, and say it "
            "does not know when evidence is absent. This is a prompt-level control, "
            "not a formal proof of faithfulness. The UI retains the exact answer, "
            "question, strategy, top-k, retrieval and generation seconds, source file, "
            "file type, page/image reference, chunk ID, similarity score, and exact "
            "chunk text. CSV is one row per retrieved chunk; JSON preserves nested "
            "source records."
        ),
        heading("7. Design choices and known challenges"),
        bullet("PDF page boundaries are preserved to keep citations auditable; scanned pages invoke OCR when extracted text is under 30 characters."),
        bullet("OCR quality varies with image resolution, rotation, contrast, and table layout. Financial tables can lose row/column associations when flattened to plain text."),
        bullet("Character-sized chunks are simple but do not align exactly to tokenizer limits or document semantics; fixed versus recursive is an experiment, not an automatic winner."),
        bullet("Cosine similarity ranks candidates but is not a calibrated confidence. The baseline uses dense retrieval only and can miss exact numbers, tickers, or rare terms."),
        bullet("A user must install Tesseract separately; model downloads and LLM endpoint availability are external runtime prerequisites."),
        bullet("Financial answers should be treated as research assistance, not investment advice; users should check cited primary sources."),
        heading("8. Application screenshots"),
        para(
            "The source UI includes upload/index controls, chunking and top-k selectors, "
            "generated answers, evidence expanders, and JSON/CSV download actions. "
            "Screenshots must be captured after launching the app with the configured "
            "local model and indexed sample dataset; the current build environment has "
            "a stale virtual-environment interpreter path, so live application "
            "screenshots were not captured in this report. Capture at minimum: (1) "
            "the upload/index sidebar, (2) a completed answer with source chunks and "
            "scores, and (3) the export controls. Do not treat this report's architecture "
            "tables as screenshots."
        ),
    ]
    ReportDocTemplate(OUTPUT / "Task_A_Report.pdf", "Task A - Finance Naive RAG").build(story)


def make_task_b():
    story = cover(
        "From Naive to Advanced RAG",
        "Production architecture enhancement plan",
        "Task B | Retrieval, evaluation, metadata, and operations",
    )
    story += [
        heading("1. Current baseline and target"),
        para(
            "The current Group 103 system is a single-stage dense retriever over "
            "page-aware chunks, followed by one grounded generation call. Its "
            "demonstrable limits are exact financial identifiers/numbers that dense "
            "embeddings blur, OCR/layout loss, false positives from semantically "
            "similar passages, missed multi-hop evidence, no calibrated abstention, "
            "and no production tenant boundary. The plan below upgrades each stage "
            "without removing source traceability."
        ),
        heading("2. Proposed architecture"),
        table(
            [
                ["Layer", "Production capability"],
                [
                    "Ingestion",
                    "Authenticated upload/API -> malware/type/size validation -> document registry/object storage -> layout-aware PDF/table extraction and OCR -> canonical text blocks with page, coordinates, document date, source URL, and extraction confidence.",
                ],
                [
                    "Chunking/indexing",
                    "Versioned, document-type-aware chunking; stable source and chunk IDs; dense vector index plus BM25 index; idempotent queues and retryable incremental updates.",
                ],
                [
                    "Query",
                    "Authenticate principal -> validate tenant and role -> apply mandatory metadata filters -> dense and sparse candidate retrieval -> Reciprocal Rank Fusion -> cross-encoder rerank -> diversity/deduplication -> evidence threshold and context budget.",
                ],
                [
                    "Answer",
                    "LLM receives selected evidence with immutable source references; structured citations point to page and text span; abstain below evidence threshold; no financial action without human review.",
                ],
                [
                    "Observe",
                    "Trace ingestion/retrieval/generation, version prompts/indexes/models, track latency/cost/errors/feedback, and alert on retrieval or access-control regressions.",
                ],
            ],
            [31 * mm, 136 * mm],
        ),
        heading("3. Hybrid retrieval and reranking"),
        subheading("Failure addressed by BM25 + dense candidate union"),
        para(
            "Dense search is effective for paraphrases and conceptual questions, but "
            "finance queries often depend on exact strings: RBI circular numbers, "
            "company/ticker names, account codes, dates, percentages, and table labels. "
            "BM25 over normalized text complements dense retrieval for those lexical "
            "matches. Run each retriever with the same tenant/date/type filters, "
            "retrieve for example 50 candidates from each, and combine ranked lists "
            "with Reciprocal Rank Fusion (RRF) rather than adding incomparable raw "
            "scores. Tune candidate counts and RRF constant on a labeled finance query "
            "set."
        ),
        subheading("Cross-encoder reranking"),
        para(
            "A cross-encoder jointly scores (question, candidate passage), improving "
            "fine-grained relevance over independent embeddings. Apply it only to the "
            "small fused candidate pool, then keep the best 5-8 diverse passages for "
            "generation. Deduplicate overlapping chunks and preserve parent/page "
            "context. This adds query latency and model serving cost, so benchmark "
            "quality gain against tail latency and cache repeated requests."
        ),
        subheading("How this changes observed failure modes"),
        bullet("Rare term or exact numeric query: BM25 can surface a passage even when the dense vector ranks it low."),
        bullet("Semantically related but non-answering chunk: cross-encoder reranking pushes down topical false positives."),
        bullet("Several facts spread across sections: larger candidate pools and diversity-aware selection improve evidence coverage; query decomposition can be added for multi-hop questions."),
        bullet("Irrelevant evidence still dominates: score thresholds and an explicit insufficient-evidence path prevent unsupported completion."),
        heading("4. Automated evaluation pipeline"),
        para(
            "Create a version-controlled evaluation set with each question, expected "
            "answer, ground-truth supporting document/page, allowed filters, and "
            "question category. Include answerable, unanswerable, exact-number, "
            "table/OCR, temporal, and multi-hop cases. Run it on each parser, chunker, "
            "embedding, retriever, reranker, prompt, and model version."
        ),
        table(
            [
                ["Metric", "What it diagnoses", "Use"],
                [
                    "Faithfulness",
                    "Whether answer claims are supported by retrieved context.",
                    "Detect unsupported claims; inspect per-claim citation correctness.",
                ],
                [
                    "Answer Relevance",
                    "Whether the answer addresses the user question.",
                    "Catch retrieval/generation drift and irrelevant verbose output.",
                ],
                [
                    "Context Precision",
                    "How much retrieved context is relevant to the question/reference.",
                    "Measure ranking noise and the cost of oversized top-k.",
                ],
                [
                    "Context Recall / Recall@k",
                    "Whether required evidence was retrieved.",
                    "Find overly restrictive candidate limits or chunk boundaries.",
                ],
                [
                    "Operational metrics",
                    "P50/P95 latency, index freshness, OCR failure rate, cost, error rate.",
                    "Set release SLOs and guard against quality/latency regressions.",
                ],
            ],
            [34 * mm, 58 * mm, 75 * mm],
        ),
        para(
            "RAGAS can provide automated reference-free and reference-based measures, "
            "but LLM-judged scores are not ground truth. Calibrate them against a "
            "human-reviewed finance subset, report confidence intervals and category "
            "breakdowns, and require human review for financial facts. Add CI gates "
            "for minimum faithfulness/context recall and maximum p95 latency; preserve "
            "per-query traces so regressions are explainable."
        ),
        heading("5. Metadata filtering and access control"),
        subheading("Metadata schema"),
        para(
            "Attach tenant_id, document_id, source_hash, file_type, document_type, "
            "publication_date, effective_date, source_url, page, section, language, "
            "sensitivity, allowed_roles, ingestion_version, and OCR confidence to "
            "documents/chunks. Validate types and provenance at ingestion; do not "
            "accept user-supplied tenant/role fields as authoritative."
        ),
        subheading("Enforcement"),
        bullet("Authenticate users with an identity provider; derive tenant and roles from signed identity claims."),
        bullet("Build mandatory tenant_id and ACL filters server-side before querying both dense and BM25 indexes; date/type filters are additional narrowing conditions."),
        bullet("Apply the same filters again to reranker candidates and citation rendering; never retrieve broadly then filter only in the UI."),
        bullet("Use tenant-isolated namespaces or collections for stronger separation; encrypt data in transit/at rest, audit access, and enforce retention/deletion across indexes and backups."),
        bullet("Test cross-tenant leakage, role revocation, stale indexes, and cache-key isolation with adversarial integration tests."),
        heading("6. Phased rollout and success criteria"),
        table(
            [
                ["Phase", "Deliverable", "Exit evidence"],
                [
                    "1. Baseline",
                    "Label finance questions; record current metrics by file type and question category.",
                    "Repeatable eval set and baseline report.",
                ],
                [
                    "2. Hybrid",
                    "BM25 + dense retrieval, RRF, filters, and query tracing.",
                    "Higher Recall@k/Context Recall for numeric and named-entity queries without unacceptable p95 regression.",
                ],
                [
                    "3. Rerank/evaluate",
                    "Cross-encoder reranker, RAGAS/human evaluation, abstention rules.",
                    "Improved context precision and faithfulness; regression gates active.",
                ],
                [
                    "4. Secure production",
                    "Identity, tenant ACL, encryption, quotas, monitoring, retention, recovery.",
                    "Access-control tests pass; SLOs, incident procedures, and audit review complete.",
                ],
            ],
            [28 * mm, 69 * mm, 70 * mm],
        ),
        heading("7. Risks and safeguards"),
        bullet("A reranker can improve ranking but cannot recover evidence missing from parsing/indexing; monitor parser/OCR confidence separately."),
        bullet("LLM-as-judge metrics can be biased or inconsistent; use human calibration and store model/version/prompt for every evaluation."),
        bullet("Hybrid retrieval increases operational complexity; use versioned indexes and shadow comparisons before routing production traffic."),
        bullet("Financial documents are time-sensitive; store publication/effective dates, filter explicitly, show dates in citations, and avoid silently blending superseded guidance."),
        bullet("Sensitive multi-tenant data must be filtered before candidate retrieval; enforce ACL tests at the service boundary rather than relying on prompt instructions."),
    ]
    ReportDocTemplate(OUTPUT / "Task_B_Enhancement_Plan.pdf", "Task B - Advanced RAG Plan").build(story)


PAPERS = [
    (
        "1",
        "Lewis, P. et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020. https://arxiv.org/abs/2005.11401",
        "Introduces RAG as a generator coupled to non-parametric dense memory and demonstrates stronger knowledge-intensive generation than parametric-only baselines. It motivates explicit, updateable evidence and provenance, while not solving noisy parsing or all retrieval errors.",
    ),
    (
        "2",
        "Karpukhin, V. et al. (2020). Dense Passage Retrieval for Open-Domain Question Answering. EMNLP 2020. https://arxiv.org/abs/2004.04906",
        "Shows that a dual-encoder dense retriever can outperform a strong BM25 baseline on selected open-domain QA benchmarks. Its result supports semantic search, but benchmark performance does not remove lexical failure cases such as exact financial identifiers.",
    ),
    (
        "3",
        "Reimers, N. and Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. EMNLP-IJCNLP 2019. https://arxiv.org/abs/1908.10084",
        "Presents sentence embeddings designed for efficient cosine similarity. This gives a foundation for precomputing document vectors and comparing a query to many chunks, unlike pairwise BERT inference for every candidate.",
    ),
    (
        "4",
        "Nogueira, R. and Cho, K. (2019). Passage Re-ranking with BERT. https://arxiv.org/abs/1901.04085",
        "Applies a query-passage BERT model to rerank retrieved passages and reports strong ranking results. It supports the proposed second-stage cross-encoder, while its computational cost favors applying it to a shortlist rather than the full corpus.",
    ),
    (
        "5",
        "Izacard, G. and Grave, E. (2021). Leveraging Passage Retrieval with Generative Models for Open Domain Question Answering. EACL 2021. https://arxiv.org/abs/2007.01282",
        "The Fusion-in-Decoder approach combines evidence from multiple retrieved passages; reported performance improves as more passages are supplied in evaluated settings. It motivates evidence aggregation, balanced against noisy context and long-context limitations.",
    ),
    (
        "6",
        "Muennighoff, N. et al. (2023). MTEB: Massive Text Embedding Benchmark. EACL 2023. https://arxiv.org/abs/2210.07316",
        "Benchmarks text embeddings across multiple tasks and finds no single method dominates every task. This cautions against selecting BGE only from a model name or one benchmark; evaluation should resemble finance retrieval queries and corpora.",
    ),
    (
        "7",
        "Liu, N. F. et al. (2023). Lost in the Middle: How Language Models Use Long Contexts. TACL 2024. https://arxiv.org/abs/2307.03172",
        "Finds that performance on information-use tasks can fall when relevant evidence is placed in the middle of long contexts. It motivates targeted top-k, compact evidence, reranking, and controlled context ordering rather than sending whole reports.",
    ),
    (
        "8",
        "Gao, Y. et al. (2024). Retrieval-Augmented Generation for Large Language Models: A Survey. https://arxiv.org/abs/2312.10997",
        "Organizes RAG into retrieval, augmentation, and generation, and surveys naive, advanced, and modular approaches. It provides the architecture map for the proposed hybrid search, reranking, filtering, and evaluation stages.",
    ),
    (
        "9",
        "Es, S. et al. (2023; revised 2025). Ragas: Automated Evaluation of Retrieval Augmented Generation. https://arxiv.org/abs/2309.15217",
        "Introduces reference-free evaluation across retrieval relevance, faithfulness, and response quality. It is relevant to automated pipelines, but metric outputs still require domain calibration and human review for consequential financial claims.",
    ),
    (
        "10",
        "Khattab, O. and Zaharia, M. (2020). ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT. SIGIR 2020. https://arxiv.org/abs/2004.12832",
        "Uses independently encoded query/document token vectors and late interaction to retain fine-grained matching while permitting document-side precomputation. It illustrates a middle ground between a single-vector retriever and expensive full pairwise reranking.",
    ),
    (
        "11",
        "Sarthi, P. et al. (2024). RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval. ICLR 2024. https://arxiv.org/abs/2401.18059",
        "Builds a hierarchy by recursively clustering and summarizing chunks, enabling retrieval at multiple abstraction levels. It addresses limitations of only retrieving short contiguous passages for long-document questions, at the cost of added indexing and summary validation.",
    ),
    (
        "12",
        "Singh, I. S. et al. (2025). ChunkRAG: Novel LLM-Chunk Filtering Method for RAG Systems. NAACL SRW 2025. https://arxiv.org/abs/2410.19572",
        "Proposes LLM-based relevance filtering at chunk level to remove loosely related evidence before generation. It directly reflects the precision problem in retrieved context; the additional model calls need latency and cost evaluation.",
    ),
    (
        "13",
        "de Moura Júnior, P. R., Lelong, J., and Blangero, A. (2026). Adaptive Chunking: Optimizing Chunking-Method Selection for RAG. LREC 2026. https://arxiv.org/abs/2603.25333",
        "Proposes document-based chunk quality metrics and adaptive chunker selection, reporting improvements on its evaluated corpus. It provides direct evidence that chunking should be evaluated rather than assumed; results may not transfer unchanged to OCR-heavy financial PDFs.",
    ),
]


def make_literature_review():
    story = cover(
        "Literature Review",
        "Foundations, chunking strategies, and retrieval bottlenecks in Naive RAG",
        "Part B | 13 research papers",
    )
    story += [
        heading("Abstract"),
        para(
            "This review synthesizes 13 papers on retrieval-augmented generation, "
            "semantic embeddings, passage ranking, long-context use, chunking, and "
            "evaluation. Together they show that grounded generation depends on a "
            "chain: reliable extraction, useful chunk boundaries, a retriever suited "
            "to query vocabulary, focused context, and faithful answer generation. "
            "A high-quality generator cannot cite evidence that was lost during "
            "parsing or failed to enter the candidate set."
        ),
        heading("1. Foundations of retrieval-augmented generation"),
        para(
            "Lewis et al. [1] formalize a model that combines parametric generation "
            "with a retrievable non-parametric memory. This improves the ability to "
            "update knowledge and expose evidence compared with relying on model "
            "weights alone. Karpukhin et al. [2] show that dense dual-encoder passage "
            "retrieval can be highly effective for open-domain QA. These works explain "
            "why the Group 103 baseline embeds extracted chunks and retrieves a small "
            "context set before generation."
        ),
        para(
            "Dense retrieval trades exact lexical matching for semantic generalization. "
            "That trade is useful when a question paraphrases the report, but exact "
            "finance terminology (identifiers, dates, rates, and tickers) can be "
            "underweighted. The baseline therefore enables semantic retrieval while "
            "the advanced plan adds a sparse BM25 channel rather than assuming dense "
            "vectors are sufficient."
        ),
        heading("2. Embedding selection and retrieval granularity"),
        para(
            "Reimers and Gurevych [3] make sentence-level representations practical "
            "for cosine-based similarity search using Siamese encoders. Muennighoff "
            "et al. [6] broaden embedding evaluation across tasks and find that no "
            "single model dominates every setting. The implication for finance RAG "
            "is empirical selection: evaluate embeddings on financial question and "
            "passage pairs, including exact-value questions, rather than relying on "
            "generic semantic similarity alone."
        ),
        para(
            "Chunk size controls retrieval granularity. Very small pieces can omit "
            "qualifiers, headings, units, or table labels; very large pieces dilute "
            "relevance and consume prompt budget. Overlap reduces boundary loss but "
            "creates duplicate evidence and extra index tokens. RAPTOR [11] extends "
            "retrieval beyond short contiguous passages by building a hierarchy of "
            "summaries. The 2026 Adaptive Chunking study [13] explicitly treats "
            "chunker choice as a measurable, document-dependent decision, while "
            "ChunkRAG [12] filters retrieved chunks by query relevance before "
            "generation."
        ),
        para(
            "For this project, fixed 1,000-character chunks with 150-character "
            "overlap form a reproducible baseline, while recursive splitting seeks "
            "paragraph/line/sentence boundaries at the same target size. Running "
            "both indexes on identical sources makes the comparison interpretable. "
            "The parameter is intentionally not claimed as optimal: financial "
            "reports and short speech PDFs have different structure, and a future "
            "study should compare token-aware and table-aware segmentation."
        ),
        heading("3. Ranking and the retrieval bottleneck"),
        para(
            "Nogueira and Cho [4] show the effectiveness of BERT passage reranking, "
            "where question and passage are judged jointly. ColBERT [10] retains "
            "fine-grained token interaction while precomputing document-side "
            "representations. Both motivate a staged design: fast dense/BM25 "
            "retrieval narrows the corpus, then a more expressive model reranks "
            "candidates. This can improve precision, but it does not recover passages "
            "missing from candidate retrieval and has serving cost."
        ),
        para(
            "Izacard and Grave [5] demonstrate generation that aggregates multiple "
            "retrieved passages. More passages can increase evidence coverage, but "
            "Liu et al. [7] find language models may use information less reliably "
            "when it is buried in the middle of long contexts. Together, these "
            "findings argue against simply maximizing top-k. Candidate recall, "
            "reranking, deduplication, and focused context assembly must be balanced."
        ),
        heading("4. Parsing, mixed formats, and evidence integrity"),
        para(
            "The reviewed RAG and retrieval papers generally assume usable text "
            "passages; their benchmark results should not be read as proof that "
            "scanned pages, charts, or financial tables are parsed faithfully. In "
            "this application, PyMuPDF extracts page text and Tesseract handles "
            "scanned-page fallback and chart images. This normalizes heterogeneous "
            "inputs into text but can flatten table rows, lose spatial relationships, "
            "or introduce OCR digit errors. Such extraction errors change what gets "
            "embedded and can cause apparently plausible but false financial "
            "answers. Page labels and exact retrieved text expose provenance, while "
            "a production system should retain layout blocks, table structure, OCR "
            "confidence, and image coordinates."
        ),
        heading("5. Generation and evaluation"),
        para(
            "RAGAS [9] separates retrieval/context quality from answer faithfulness "
            "and relevance, offering an automated evaluation path. Gao et al. [8] "
            "survey broader RAG components and emphasize evaluation as a continuing "
            "challenge. These frameworks help compare chunkers, embeddings, k, and "
            "rerankers systematically, but automated judges can share model biases "
            "and may miss domain-specific numeric mistakes. A finance evaluation "
            "should therefore combine automated scores with a human-verified "
            "question set, source-span checks, and category-specific error analysis."
        ),
        heading("6. Synthesis for the Group 103 system"),
        table(
            [
                ["Evidence from research", "Design implication"],
                [
                    "RAG exposes non-parametric evidence [1]; dense retrieval works well in QA [2].",
                    "Index passages and cite source chunks rather than relying on model memory.",
                ],
                [
                    "Embedding performance varies by task [3, 6].",
                    "Compare retrieval on finance questions; treat current model as a baseline.",
                ],
                [
                    "Chunk boundaries, hierarchical retrieval, and chunk filtering matter [11-13].",
                    "Compare fixed and recursive chunking; later test table-aware/adaptive segmentation and post-retrieval filtering.",
                ],
                [
                    "Reranking can improve passage order [4, 10]; long contexts can be underused [7].",
                    "Use a bounded candidate shortlist, rerank, deduplicate, then construct concise context.",
                ],
                [
                    "Automated RAG metrics provide multiple quality dimensions [8, 9].",
                    "Track faithfulness, answer relevance, context precision/recall, and validate against human finance judgments.",
                ],
            ],
            [78 * mm, 89 * mm],
        ),
        heading("7. Limitations of this review"),
        para(
            "The selected works span benchmark studies, methods, surveys, and recent "
            "chunk-filtering/adaptive-chunking research; they do not form a "
            "systematic review or a direct head-to-head evaluation on this RBI corpus. "
            "Reported gains are specific to each paper's data, model, and protocol. "
            "The application's actual chunking winner, OCR accuracy, and answer "
            "faithfulness must be measured locally before making empirical claims."
        ),
        heading("References"),
    ]
    for number, citation, synopsis in PAPERS:
        story.append(
            Paragraph(
                f"[{number}] {escape(citation)}",
                styles["Reference"],
            )
        )
    ReportDocTemplate(
        OUTPUT / "Literature_Review.pdf",
        "Literature Review - Foundations and RAG",
    ).build(story)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    make_task_a()
    make_task_b()
    make_literature_review()
    print("Created:")
    for pdf in sorted(OUTPUT.glob("*.pdf")):
        print(f" - {pdf.name} ({pdf.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
