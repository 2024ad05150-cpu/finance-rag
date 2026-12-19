import csv
import io
import json
from pathlib import Path

import streamlit as st
from chromadb.errors import ChromaError
from openai import OpenAIError

import rag


DISPLAYABLE_ERRORS = (
    ValueError,
    OSError,
    RuntimeError,
    ChromaError,
    OpenAIError,
)


def export_csv(items):
    output = io.StringIO()
    fields = [
        "question",
        "answer",
        "strategy",
        "top_k",
        "retrieval_s",
        "generation_s",
        "chunk_id",
        "file",
        "file_type",
        "location",
        "similarity",
        "chunk_text",
    ]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for item in items:
        sources = item.get("sources", [])
        if not sources:
            writer.writerow(
                {key: item.get(key, "") for key in fields if key in item}
            )
        for source in sources:
            writer.writerow(
                {
                    "question": item["question"],
                    "answer": item["answer"],
                    "strategy": item["strategy"],
                    "top_k": item["top_k"],
                    "retrieval_s": item["retrieval_s"],
                    "generation_s": item["generation_s"],
                    "chunk_id": source["chunk_id"],
                    "file": source["file"],
                    "file_type": source.get("file_type", ""),
                    "location": source["location"],
                    "similarity": source["similarity"],
                    "chunk_text": source["text"],
                }
            )
    return output.getvalue()


def format_bytes(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024


def index_document(name, data, file_status):
    with st.status(f"Checking {name}", expanded=False) as status:
        try:
            if rag.is_indexed(name, data):
                file_status[name] = "Indexed"
                status.update(label=f"Already indexed: {name}", state="complete")
                st.caption("Unchanged file; skipped.")
                return

            file_status[name] = "Indexing"
            status.update(label=f"Indexing {name}", state="running")
            counts = rag.ingest(name, data)
        except DISPLAYABLE_ERRORS as exc:
            file_status[name] = "Failed"
            status.update(label=f"Could not index {name}", state="error")
            st.error(f"{name} was not indexed: {exc}")
        else:
            file_status[name] = "Indexed"
            status.update(label=f"Indexed {name}", state="complete")
            st.caption(
                f"{counts['fixed']:,} fixed · {counts['recursive']:,} recursive chunks"
            )


def render_answer(item):
    with st.container(border=True):
        with st.chat_message("user"):
            st.markdown(item["question"])

        answer_column, source_column = st.columns([1.05, 0.95], gap="large")
        with answer_column:
            st.markdown("#### Answer")
            st.markdown(item["answer"])
            with st.expander("Copy answer"):
                st.code(item["answer"])

            with st.expander("Retrieval metrics"):
                metric_columns = st.columns(3)
                metric_columns[0].metric("Retrieval", f"{item['retrieval_s']} s")
                metric_columns[1].metric("Generation", f"{item['generation_s']} s")
                metric_columns[2].metric("Top-K", item["top_k"])
                scores = [hit["similarity"] for hit in item.get("sources", [])]
                st.caption(
                    "Similarity scores: "
                    + (", ".join(f"{score:.4f}" for score in scores) or "No sources")
                )

        with source_column:
            st.markdown("#### Retrieved sources")
            sources = item.get("sources", [])
            if not sources:
                st.info("No source chunks were retrieved.")
            for rank, hit in enumerate(sources, 1):
                title = (
                    f"{rank}. {hit['file']} · {hit['location']} · "
                    f"{hit['similarity']:.4f}"
                )
                with st.expander(title):
                    st.caption(
                        f"Strategy: {item['strategy'].capitalize()} · "
                        f"Type: {hit.get('file_type', 'unknown')}"
                    )
                    st.caption(f"Chunk ID: {hit['chunk_id']}")
                    st.code(hit["text"])


def comparison_rows(items):
    paired_runs = {}
    for item in items:
        paired_runs.setdefault(item["question"], {})[item["strategy"]] = item

    rows = []
    for question, runs in paired_runs.items():
        if not all(strategy in runs for strategy in rag.STRATEGIES):
            continue
        for strategy in rag.STRATEGIES:
            item = runs[strategy]
            similarities = [
                hit["similarity"] for hit in item.get("sources", [])
            ]
            rows.append(
                {
                    "Question": question,
                    "Strategy": strategy.capitalize(),
                    "Top-K": item["top_k"],
                    "Retrieval (s)": item["retrieval_s"],
                    "Generation (s)": item["generation_s"],
                    "Highest similarity": (
                        max(similarities) if similarities else None
                    ),
                }
            )
    return rows


st.set_page_config(page_title="FinanceRAG AI", layout="wide")
st.markdown(
    """
    <style>
    :root {
        --finance-bg: #111518;
        --finance-surface: #191f23;
        --finance-surface-raised: #20282d;
        --finance-border: #303a40;
        --finance-text: #e8edef;
        --finance-muted: #9aa8ae;
        --finance-accent: #65c6b3;
    }
    [data-testid="stAppViewContainer"] {
        background: var(--finance-bg);
        color: var(--finance-text);
    }
    [data-testid="stSidebar"] {
        background: #171c20;
        border-right: 1px solid var(--finance-border);
    }
    [data-testid="stHeader"] { background: rgba(17, 21, 24, 0.92); }
    .block-container {
        max-width: 1500px;
        padding-top: 1.6rem;
        padding-bottom: 5rem;
    }
    h1, h2, h3 { letter-spacing: -0.025em; }
    [data-testid="stMetric"] {
        background: var(--finance-surface);
        border: 1px solid var(--finance-border);
        border-radius: 0.75rem;
        padding: 0.85rem 1rem;
    }
    [data-testid="stChatMessage"] {
        background: var(--finance-surface);
        border: 1px solid var(--finance-border);
        border-radius: 0.75rem;
        padding: 0.4rem 0.8rem;
    }
    [data-testid="stExpander"] {
        border-color: var(--finance-border);
        border-radius: 0.65rem;
        background: var(--finance-surface);
    }
    .st-key-chat-history {
        max-height: calc(100vh - 18rem);
        min-height: 15rem;
        overflow-y: auto;
        padding: 0.2rem 0.35rem 0.8rem 0.1rem;
    }
    @media (max-width: 768px) {
        .block-container { padding: 1rem 0.8rem 5rem; }
        .st-key-chat-history { max-height: calc(100vh - 15rem); min-height: 12rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

log = st.session_state.setdefault("log", [])
file_status = st.session_state.setdefault("file_status", {})
stats = None
indexed_files = None
index_error = None

with st.sidebar:
    st.markdown("### Knowledge Base")
    files = st.file_uploader(
        "Upload documents",
        type=["pdf", "txt", "png", "jpg", "jpeg"],
        accept_multiple_files=True,
        help="Upload PDFs, text files, or images containing financial information.",
    )
    if files:
        st.markdown("**Selected files**")
        for uploaded in files:
            state = file_status.get(uploaded.name, "Ready to index")
            st.caption(f"{uploaded.name} · {format_bytes(uploaded.size)} · {state}")

    if st.button(
        "Index uploaded files",
        type="primary",
        disabled=not files,
        use_container_width=True,
    ):
        for uploaded in files:
            index_document(uploaded.name, uploaded.getvalue(), file_status)

    sample_data = Path(__file__).resolve().parent / "data"
    if st.button("Index bundled sample dataset", use_container_width=True):
        for path in sorted(sample_data.rglob("*")):
            if path.is_file() and path.suffix.lower() in rag.SUPPORTED_EXTENSIONS:
                index_document(path.name, path.read_bytes(), file_status)

    st.divider()
    st.markdown("### Retrieval Configuration")
    strategy = st.radio(
        "Chunking strategy",
        rag.STRATEGIES,
        index=1,
        format_func=lambda value: value.capitalize(),
        help="Both indexes are maintained; this chooses which one to query.",
    )
    k = st.slider("Top-K chunks", 1, 10, 4)
    st.caption(f"Chunk size: {rag.SIZE:,} characters · overlap: {rag.OVERLAP}")

    st.divider()
    st.markdown("### Index Statistics")
    try:
        stats = rag.index_stats()
        metadata_result = rag.collection("fixed").get(include=["metadatas"])
        indexed_files = sorted(
            {
                metadata["file"]
                for metadata in metadata_result["metadatas"]
                if metadata and metadata.get("file")
            }
        )
        fixed_column, recursive_column = st.columns(2)
        fixed_column.metric("Fixed chunks", f"{stats['fixed']:,}")
        recursive_column.metric("Recursive chunks", f"{stats['recursive']:,}")
        st.caption(f"{len(indexed_files):,} indexed documents")
    except ChromaError as exc:
        index_error = exc
        st.warning(f"Index statistics unavailable: {exc}")

    if log:
        st.divider()
        st.markdown("### Export")
        st.download_button(
            "Download JSON",
            json.dumps(log, indent=2, ensure_ascii=False),
            "finance_rag_qa_log.json",
            "application/json",
            use_container_width=True,
        )
        st.download_button(
            "Download CSV",
            export_csv(log),
            "finance_rag_qa_log.csv",
            "text/csv",
            use_container_width=True,
        )

processing = any(value == "Indexing" for value in file_status.values())
has_failures = any(value == "Failed" for value in file_status.values())
if index_error:
    index_state = "Unavailable"
elif processing:
    index_state = "Indexing"
elif has_failures:
    index_state = "Needs attention"
elif stats and stats["fixed"] + stats["recursive"] > 0:
    index_state = "Ready"
else:
    index_state = "Empty"

brand_column, clear_column = st.columns(
    [5, 1],
    vertical_alignment="center",
)
with brand_column:
    st.title("FinanceRAG AI")
    st.caption("Financial document research · grounded answers with traceable sources")
with clear_column:
    if st.button("Clear conversation", disabled=not log, use_container_width=True):
        st.session_state["log"] = []
        st.rerun()

documents_column, chunks_column, state_column = st.columns(3)
with documents_column:
    st.metric(
        "Indexed documents",
        f"{len(indexed_files):,}" if indexed_files is not None else "Unavailable",
    )
with chunks_column:
    chunk_total = stats["fixed"] + stats["recursive"] if stats else None
    st.metric("Indexed chunks", f"{chunk_total:,}" if chunk_total is not None else "Unavailable")
with state_column:
    st.metric("Index status", index_state)

if index_error:
    st.warning(f"Index status could not be read: {index_error}")

with st.expander("Fixed vs Recursive comparison", expanded=False):
    st.caption(
        "Recorded retrieval/generation timings and similarity for paired questions."
    )
    rows = comparison_rows(log)
    if rows:
        st.dataframe(rows, hide_index=True, use_container_width=True)
    else:
        st.info(
            "No paired results yet. Ask the same question once with Fixed and "
            "once with Recursive to compare the recorded timings and similarities."
        )

with st.container(key="chat-history"):
    for item in log:
        render_answer(item)
    loading_placeholder = st.empty()

question = st.chat_input("Ask a question about your indexed financial documents")
if question:
    try:
        with loading_placeholder.container():
            with st.spinner("Retrieving evidence and generating a grounded answer..."):
                item = rag.answer(question, strategy, k)
        log.append(item)
        with loading_placeholder.container():
            render_answer(item)
    except DISPLAYABLE_ERRORS as exc:
        with loading_placeholder.container():
            st.error(
                "The query could not be completed. Confirm that the embedding "
                "model is available and the configured LLM is running. "
                f"Details: {exc}"
            )
