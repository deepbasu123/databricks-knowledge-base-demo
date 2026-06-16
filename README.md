# 📚 Internal Knowledge Base on Databricks

Turn a folder of Markdown docs into a governed, searchable, AI-answerable internal knowledge base, entirely inside your own Databricks workspace.

This is a self-contained demo. Clone it, run one notebook, and you'll have a working "ask our docs" pipeline built on Unity Catalog Volumes, Foundation Model embeddings, semantic search, and RAG, with charts at every step so it's easy to follow.

![pipeline](https://img.shields.io/badge/pattern-Volumes%20%E2%86%92%20Bronze%20%E2%86%92%20Silver%20%E2%86%92%20Gold%20%E2%86%92%20RAG-FF3621)

## What you get

| Step | What happens |
|------|--------------|
| **Volume** | 22 sample Markdown docs land in a governed Unity Catalog Volume |
| **Bronze** | Raw files read into a Delta table |
| **Silver** | Docs split into overlapping text chunks |
| **Gold** | Chunks embedded with the `databricks-gte-large-en` Foundation Model |
| **Search** | Cosine-similarity semantic search (shown in NumPy so you can see it) |
| **RAG** | A chat model answers questions using the retrieved docs, with citations |
| **Governance** | Permissions (`READ/WRITE VOLUME`) and audit via `system.access.audit` |
| **Knowledge Assistant** | Steps to point Agent Bricks Knowledge Assistant at the same Volume, plus a runnable cell to query the built assistant endpoint |
| **Production** | Mosaic AI Vector Search index reference code + the Agent Framework path |

The sample docs are for a fictional "Acme Corporation" (IT support, HR, Engineering, Product, Security), so the semantic search has genuinely different topics to tell apart.

## Requirements

- A Databricks workspace with **Unity Catalog** enabled
- **Serverless** notebook compute (or any cluster on **DBR 14.3 LTS+**)
- Access to **Foundation Model APIs** (the `databricks-gte-large-en` embedding endpoint and a chat endpoint). These are on by default in most workspaces.
- Permission to create a schema and a Volume in some catalog

No libraries to install, no API keys, no external services.

## How to run it

1. **Clone this repo as a Git folder in Databricks**
   In your workspace: **Workspace → Create → Git folder**, paste this repo's URL, and clone. (Cloning as a Git folder is what lets the notebook find the `sample_docs/` next to it.)

2. **Open** `notebooks/knowledge_base_demo`.

3. **Set the widgets at the top** (or accept the defaults):
   - `catalog` – a catalog you can write to (default `main`)
   - `schema` – created if it doesn't exist (default `knowledge_base_demo`)
   - `volume` – created if it doesn't exist (default `raw_docs`)
   - `embedding_endpoint` – default `databricks-gte-large-en`
   - `chat_endpoint` – default `databricks-claude-opus-4-8` (change to any chat endpoint you have, e.g. `databricks-meta-llama-3-3-70b-instruct`; the notebook auto-falls back to an available one if the default isn't in your workspace)
   - `knowledge_assistant_endpoint` – optional; leave blank, or paste the serving-endpoint name of an Agent Bricks Knowledge Assistant to query it live in step 10a

4. **Run all.** It takes a couple of minutes. Everything is created under `<catalog>.<schema>` and can be removed with the cleanup cell at the end.

The notebook runs end to end with no library installs. Step 10 covers the production path: how to point Agent Bricks Knowledge Assistant at the same Volume (with a runnable cell to query a built assistant), and Mosaic AI Vector Search index reference code, rather than provisioning a billed endpoint for you.

## Repo layout

```
databricks-knowledge-base-demo/
├── README.md
├── notebooks/
│   └── knowledge_base_demo.py     # the whole demo, run top to bottom
└── sample_docs/                   # 22 fictional Markdown docs
    ├── it_support/   (6)
    ├── hr/           (6)
    ├── engineering/  (5)
    ├── product/      (3)
    └── security/     (2)
```

## Swapping in your own docs

Drop your own `.md` / `.txt` files into `sample_docs/` (any folder structure, the first folder level becomes the "category"), or point the load step at a Volume you've already filled. The rest of the pipeline doesn't change.

## A few things worth knowing

- **Volumes aren't Delta** — there's no built-in file versioning. Keep Git (or cloud object versioning) as the source of truth for the docs themselves.
- **Embeddings cost tokens.** This demo embeds ~66 small chunks, which is tiny, but it's pay-per-token Foundation Model usage.
- **Vector Search endpoints are billed, always-on compute** and take a few minutes to provision. That's why step 10 shows the index code as a reference rather than spinning one up for you.
- **`.md` and `.txt` are read as plain text.** For PDFs, Word docs, and slide decks you'd add a parse step with [`ai_parse_document`](https://docs.databricks.com/aws/en/sql/language-manual/functions/ai_parse_document) (it handles PDF, DOC/DOCX, PPT/PPTX and images, up to 100 MB / 500 pages, not Excel).

## Where to go next

- [Mosaic AI Vector Search](https://docs.databricks.com/aws/en/generative-ai/vector-search)
- [Mosaic AI Agent Framework](https://docs.databricks.com/aws/en/generative-ai/agent-framework/unstructured-retrieval-tools)
- [Knowledge Assistant (Agent Bricks)](https://docs.databricks.com/aws/en/generative-ai/agent-bricks/knowledge-assistant)
- [Unity Catalog Volumes](https://docs.databricks.com/aws/en/volumes/)

---

*Sample content is fictional. Provided as-is for demonstration.*
