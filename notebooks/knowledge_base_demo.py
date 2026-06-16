# Databricks notebook source
# MAGIC %md
# MAGIC # 📚 Internal Knowledge Base on Databricks
# MAGIC
# MAGIC This notebook turns a folder of Markdown docs into a searchable, AI-answerable internal knowledge base, all inside your own workspace and governed by Unity Catalog.
# MAGIC
# MAGIC **What it does, end to end:**
# MAGIC 1. Loads sample Markdown docs into a **Unity Catalog Volume** (governed file storage)
# MAGIC 2. **Bronze** → reads the raw files into a Delta table
# MAGIC 3. **Silver** → splits each doc into overlapping text chunks
# MAGIC 4. **Gold** → embeds the chunks with a **Foundation Model API** embedding model
# MAGIC 5. Runs **semantic search** and a small **RAG** (retrieval-augmented generation) Q&A
# MAGIC 6. Shows the **governance** story (permissions + audit) and the **production** path (Vector Search + Knowledge Assistant)
# MAGIC
# MAGIC There are charts at every step so you can *see* what's happening.
# MAGIC
# MAGIC > **Compute:** run this on **Serverless** (or any DBR 14.3 LTS+ cluster). Nothing to install, everything used here (pandas, numpy, matplotlib, the Databricks SDK, Foundation Model APIs) is already available.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Setup
# MAGIC
# MAGIC Set where the knowledge base lives. Defaults work for most workspaces; change the catalog if `main` isn't available to you. Everything is created under `<catalog>.<schema>` and is fully removable in the last cell.

# COMMAND ----------

dbutils.widgets.text("catalog", "main", "1. Catalog")
dbutils.widgets.text("schema", "knowledge_base_demo", "2. Schema")
dbutils.widgets.text("volume", "raw_docs", "3. Volume name")
dbutils.widgets.text("embedding_endpoint", "databricks-gte-large-en", "4. Embedding endpoint")
dbutils.widgets.text("chat_endpoint", "databricks-claude-opus-4-8", "5. Chat endpoint (for RAG)")
dbutils.widgets.text("knowledge_assistant_endpoint", "", "6. Knowledge Assistant endpoint (optional)")

CATALOG = dbutils.widgets.get("catalog").strip()
SCHEMA = dbutils.widgets.get("schema").strip()
VOLUME = dbutils.widgets.get("volume").strip()
EMBEDDING_ENDPOINT = dbutils.widgets.get("embedding_endpoint").strip()
CHAT_ENDPOINT = dbutils.widgets.get("chat_endpoint").strip()
KA_ENDPOINT = dbutils.widgets.get("knowledge_assistant_endpoint").strip()

VOLUME_PATH = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}"
print(f"Knowledge base target : {CATALOG}.{SCHEMA}")
print(f"Volume path           : {VOLUME_PATH}")
print(f"Embedding endpoint    : {EMBEDDING_ENDPOINT}")
print(f"Chat endpoint         : {CHAT_ENDPOINT}")

# COMMAND ----------

# Create the schema and the governed Volume that will hold the raw documents.
spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{CATALOG}`.`{SCHEMA}`")
spark.sql(f"CREATE VOLUME IF NOT EXISTS `{CATALOG}`.`{SCHEMA}`.`{VOLUME}`")
print(f"✅ Schema and Volume ready: {VOLUME_PATH}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Load the sample docs into the Volume
# MAGIC
# MAGIC The repo ships with 22 sample Markdown docs for a fictional "Acme Corporation" (IT, HR, Engineering, Product, Security). This cell finds them in the cloned repo and copies them into the Volume, recreating the folder structure.
# MAGIC
# MAGIC In real life this is where you'd land your own `.md` / `.pdf` / `.txt` files: drag-and-drop in Catalog Explorer, the CLI (`databricks fs cp`), the SDK, or an ingestion job.

# COMMAND ----------

import os, shutil

# Locate the repo's sample_docs folder relative to this notebook (works when the
# repo is cloned as a Databricks Git folder). Override with a widget if needed.
def find_sample_docs():
    try:
        ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
        nb_path = ctx.notebookPath().get()  # e.g. /Users/me/databricks-knowledge-base-demo/notebooks/knowledge_base_demo
        repo_root = os.path.dirname(os.path.dirname(nb_path))  # .../databricks-knowledge-base-demo
        candidate = "/Workspace" + repo_root + "/sample_docs"
        if os.path.isdir(candidate):
            return candidate
    except Exception as e:
        print("Auto-detect note:", e)
    return None

SAMPLE_DOCS = find_sample_docs()
if not SAMPLE_DOCS:
    raise FileNotFoundError(
        "Could not find sample_docs/. Clone this repo as a Databricks Git folder "
        "(Workspace > Create > Git folder) so the notebook sits next to sample_docs/, "
        "then re-run. See the README for steps."
    )
print("Found sample docs at:", SAMPLE_DOCS)

# Copy the tree into the Volume.
copied = 0
for root, _, files in os.walk(SAMPLE_DOCS):
    for f in files:
        if not f.endswith(".md"):
            continue
        rel = os.path.relpath(os.path.join(root, f), SAMPLE_DOCS)
        dest = os.path.join(VOLUME_PATH, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(root, f), dest)
        copied += 1
print(f"✅ Copied {copied} Markdown files into {VOLUME_PATH}")

# COMMAND ----------

# Quick look at what's now in the Volume
display(dbutils.fs.ls(f"{VOLUME_PATH}"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Explore the knowledge base
# MAGIC
# MAGIC Before any AI, let's just look at what we have: how many docs per area, and how big they are.

# COMMAND ----------

import pandas as pd
import matplotlib.pyplot as plt

# Walk the Volume and build a simple inventory dataframe
rows = []
for root, _, files in os.walk(VOLUME_PATH):
    for f in files:
        if not f.endswith(".md"):
            continue
        path = os.path.join(root, f)
        category = os.path.relpath(root, VOLUME_PATH).split(os.sep)[0]
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
        rows.append({
            "category": category,
            "file": f,
            "words": len(text.split()),
            "chars": len(text),
        })

docs_df = pd.DataFrame(rows).sort_values(["category", "file"]).reset_index(drop=True)
print(f"Total documents: {len(docs_df)}")
display(docs_df)

# COMMAND ----------

# Chart: documents per category + word-count distribution
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

cat_counts = docs_df["category"].value_counts().sort_index()
axes[0].bar(cat_counts.index, cat_counts.values, color="#FF3621")
axes[0].set_title("Documents per category", fontsize=13, fontweight="bold")
axes[0].set_ylabel("number of docs")
axes[0].tick_params(axis="x", rotation=20)

axes[1].hist(docs_df["words"], bins=12, color="#1B3139", edgecolor="white")
axes[1].set_title("Document length (words)", fontsize=13, fontweight="bold")
axes[1].set_xlabel("words per doc")
axes[1].set_ylabel("number of docs")

plt.tight_layout()
display(fig)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Bronze — read the raw files into Delta
# MAGIC
# MAGIC We read every Markdown file as text into a Delta table. This is the governed, queryable copy of the raw knowledge. (For incremental, scheduled loads you'd use **Auto Loader** here.)

# COMMAND ----------

from pyspark.sql import functions as F

bronze = (
    spark.read.format("text").option("wholetext", True)
    .load(f"{VOLUME_PATH}/*/*.md")
    .withColumn("path", F.col("_metadata.file_path"))
    .withColumnRenamed("value", "content")
    .withColumn("category", F.regexp_extract("path", r"/([^/]+)/[^/]+\.md$", 1))
    .withColumn("file_name", F.regexp_extract("path", r"/([^/]+\.md)$", 1))
    # title = first line of the doc with any leading "# " stripped
    .withColumn("title", F.regexp_replace(F.split(F.col("content"), "\n").getItem(0), r"^#+\s*", ""))
)

BRONZE_TBL = f"`{CATALOG}`.`{SCHEMA}`.docs_bronze"
bronze.write.mode("overwrite").saveAsTable(BRONZE_TBL)
print(f"✅ Bronze table written: {CATALOG}.{SCHEMA}.docs_bronze  ({bronze.count()} rows)")
display(spark.table(BRONZE_TBL).select("category", "file_name", "title", F.length("content").alias("chars")))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Silver — chunk the documents
# MAGIC
# MAGIC LLM retrieval works best on small passages, not whole docs. We split each document into overlapping word-based chunks. (~180 words, 40-word overlap, simple and dependency-free; in production you might chunk on Markdown headings.)

# COMMAND ----------

CHUNK_WORDS = 180
OVERLAP_WORDS = 40

def chunk_text(text, size=CHUNK_WORDS, overlap=OVERLAP_WORDS):
    words = text.split()
    if not words:
        return []
    step = max(1, size - overlap)
    return [" ".join(words[i:i + size]) for i in range(0, len(words), step)]

bronze_pd = spark.table(BRONZE_TBL).toPandas()
chunk_rows = []
for _, r in bronze_pd.iterrows():
    for j, ch in enumerate(chunk_text(r["content"])):
        chunk_rows.append({
            "chunk_id": f'{r["category"]}/{r["file_name"]}#{j}',
            "category": r["category"],
            "file_name": r["file_name"],
            "title": r["title"],
            "chunk_index": j,
            "chunk_text": ch,
            "word_count": len(ch.split()),
        })

chunks_pd = pd.DataFrame(chunk_rows)
print(f"✅ {len(chunks_pd)} chunks from {len(bronze_pd)} documents")
display(chunks_pd.head(8))

# COMMAND ----------

# Chart: chunks per category + chunk-size distribution
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

cc = chunks_pd["category"].value_counts().sort_index()
axes[0].bar(cc.index, cc.values, color="#00A972")
axes[0].set_title("Chunks per category", fontsize=13, fontweight="bold")
axes[0].set_ylabel("number of chunks")
axes[0].tick_params(axis="x", rotation=20)

axes[1].hist(chunks_pd["word_count"], bins=15, color="#1B3139", edgecolor="white")
axes[1].set_title("Chunk size (words)", fontsize=13, fontweight="bold")
axes[1].set_xlabel("words per chunk")
axes[1].set_ylabel("number of chunks")

plt.tight_layout()
display(fig)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Gold — embed the chunks with a Foundation Model
# MAGIC
# MAGIC We send each chunk to the `databricks-gte-large-en` embedding endpoint (pay-per-token Foundation Model API). Each chunk becomes a 1024-dimension vector that captures its meaning. No keys, no external services, governed by Unity Catalog.

# COMMAND ----------

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

def embed_batch(texts, endpoint=EMBEDDING_ENDPOINT, batch_size=48):
    out = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        resp = w.serving_endpoints.query(name=endpoint, input=batch)
        out.extend([d.embedding for d in resp.data])
    return out

import numpy as np

embeddings = embed_batch(chunks_pd["chunk_text"].tolist())
chunks_pd["embedding"] = embeddings  # kept in-memory for the demo search + plots
EMB_DIM = len(embeddings[0])
print(f"✅ Embedded {len(embeddings)} chunks into {EMB_DIM}-dimensional vectors")

# Persist the gold table as Delta. This is the source Vector Search indexes;
# with a Delta Sync index, Vector Search computes and stores the vectors for you,
# so the table just needs the chunk text + metadata.
GOLD_TBL = f"`{CATALOG}`.`{SCHEMA}`.docs_chunked_gold"
gold_cols = ["chunk_id", "category", "file_name", "title", "chunk_index", "chunk_text", "word_count"]
spark.createDataFrame(chunks_pd[gold_cols]) \
    .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(GOLD_TBL)
print(f"✅ Gold table written: {CATALOG}.{SCHEMA}.docs_chunked_gold")

# COMMAND ----------

# MAGIC %md
# MAGIC ### What do the embeddings look like?
# MAGIC
# MAGIC 1024 dimensions is impossible to plot, so we project down to 2D with PCA (pure NumPy, no extra libraries). Chunks about similar topics should cluster together, and they color cleanly by category, which is a good sign the embeddings captured meaning.

# COMMAND ----------

# PCA via NumPy SVD -> 2D
X = np.array(chunks_pd["embedding"].tolist())
Xc = X - X.mean(axis=0)
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
coords = Xc @ Vt[:2].T

fig, ax = plt.subplots(figsize=(11, 7))
palette = ["#FF3621", "#00A972", "#1B3139", "#FFAB00", "#8BCAE7"]
for color, cat in zip(palette, sorted(chunks_pd["category"].unique())):
    m = chunks_pd["category"].values == cat
    ax.scatter(coords[m, 0], coords[m, 1], s=70, alpha=0.75, label=cat, color=color, edgecolors="white")
ax.set_title("Chunk embeddings projected to 2D (PCA), colored by category", fontsize=13, fontweight="bold")
ax.set_xlabel("component 1"); ax.set_ylabel("component 2")
ax.legend(title="category")
plt.tight_layout()
display(fig)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Semantic search
# MAGIC
# MAGIC Now the payoff. We embed a question the same way, then rank every chunk by **cosine similarity**. This is exactly what a vector index does under the hood, here we do it in NumPy so you can see it.

# COMMAND ----------

MATRIX = np.array(chunks_pd["embedding"].tolist())
MATRIX_NORM = MATRIX / np.linalg.norm(MATRIX, axis=1, keepdims=True)

def search(query, k=5):
    qv = np.array(embed_batch([query])[0])
    qv = qv / np.linalg.norm(qv)
    scores = MATRIX_NORM @ qv
    top = np.argsort(scores)[::-1][:k]
    res = chunks_pd.iloc[top][["category", "file_name", "title", "chunk_text"]].copy()
    res.insert(0, "similarity", scores[top].round(3))
    return res

QUESTION = "How do I set up the VPN on my laptop?"
results = search(QUESTION)
print(f"Q: {QUESTION}\n")
display(results)

# COMMAND ----------

# Chart: similarity scores of the top matches
fig, ax = plt.subplots(figsize=(11, 4.5))
labels = [f'{r.file_name}\n#{i}' for i, r in enumerate(results.itertuples())]
ax.barh(range(len(results)), results["similarity"].values, color="#FF3621")
ax.set_yticks(range(len(results)))
ax.set_yticklabels(results["file_name"].values)
ax.invert_yaxis()
ax.set_xlabel("cosine similarity")
ax.set_title(f'Top matches for: "{QUESTION}"', fontsize=12, fontweight="bold")
for i, v in enumerate(results["similarity"].values):
    ax.text(v + 0.005, i, f"{v:.3f}", va="center")
plt.tight_layout()
display(fig)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Try a few more questions
# MAGIC
# MAGIC Notice the retrieved docs come from the *right* area each time, even when the question doesn't share keywords with the doc.

# COMMAND ----------

for q in [
    "What's the policy for working from home?",
    "How do I expense a client dinner?",
    "What do I do during a production outage?",
    "How are confidential documents supposed to be handled?",
]:
    top = search(q, k=1).iloc[0]
    print(f"Q: {q}")
    print(f"   → {top.file_name} ({top.category})  similarity={top.similarity}\n")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. RAG — let an LLM answer using the retrieved docs
# MAGIC
# MAGIC Retrieval finds the right passages; the chat model turns them into a grounded answer with citations. This is the core of any "ask our docs" assistant.

# COMMAND ----------

from databricks.sdk.service.serving import ChatMessage, ChatMessageRole

# Resolve a chat endpoint that actually exists in this workspace, so the demo
# is portable. Uses the widget value if available, else picks a sensible default.
def resolve_chat_endpoint(preferred):
    names = [e.name for e in w.serving_endpoints.list()]
    if preferred in names:
        return preferred
    priority = [
        "databricks-claude-opus-4-8", "databricks-claude-3-7-sonnet",
        "databricks-meta-llama-3-3-70b-instruct", "databricks-meta-llama-3-1-70b-instruct",
        "databricks-dbrx-instruct", "databricks-mixtral-8x7b-instruct",
    ]
    for p in priority:
        if p in names:
            return p
    for n in names:
        if any(k in n.lower() for k in ["llama", "claude", "gpt", "mixtral", "dbrx", "gemini", "qwen"]):
            return n
    raise RuntimeError("No chat endpoint found. Set the 'chat_endpoint' widget to one you have access to.")

CHAT_ENDPOINT = resolve_chat_endpoint(CHAT_ENDPOINT)
print(f"Using chat endpoint: {CHAT_ENDPOINT}")

def answer(question, k=4):
    hits = search(question, k=k)
    context = "\n\n".join(
        f"[{r.file_name}] {r.chunk_text}" for r in hits.itertuples()
    )
    prompt = (
        "You are Acme's internal help assistant. Answer the question using ONLY the context below. "
        "Cite the source file names in [brackets]. If the answer isn't in the context, say so.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    resp = w.serving_endpoints.query(
        name=CHAT_ENDPOINT,
        messages=[ChatMessage(role=ChatMessageRole.USER, content=prompt)],
        max_tokens=400,
    )
    return resp.choices[0].message.content, hits

q = "I'm a new hire. How do I get a laptop and set up MFA?"
ans, hits = answer(q)
print(f"Q: {q}\n")
print(ans)
print("\nSources used:", ", ".join(hits["file_name"].tolist()))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 9. Governance — the reason to do this in Databricks
# MAGIC
# MAGIC Everything above is governed by Unity Catalog. You control who can read the docs, and every file access is audited.
# MAGIC
# MAGIC **Permissions** (run as the volume owner; shown here as examples):
# MAGIC ```sql
# MAGIC -- let a group read the raw docs
# MAGIC GRANT READ VOLUME ON VOLUME main.knowledge_base_demo.raw_docs TO `knowledge-readers`;
# MAGIC -- let the docs team add/update files
# MAGIC GRANT WRITE VOLUME ON VOLUME main.knowledge_base_demo.raw_docs TO `docs-authors`;
# MAGIC ```
# MAGIC A reader needs `USE CATALOG` + `USE SCHEMA` + `READ VOLUME` to open a file.
# MAGIC
# MAGIC **Audit** — every file read/write lands in `system.access.audit` under the `filesystem` service, so you can answer "who accessed what" without extra tooling.

# COMMAND ----------

# Show the privileges currently on the Volume
display(spark.sql(f"SHOW GRANTS ON VOLUME `{CATALOG}`.`{SCHEMA}`.`{VOLUME}`"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 10. Production path
# MAGIC
# MAGIC The in-notebook NumPy search is perfect for understanding the idea and for small corpora. For a real, always-on knowledge base, you swap the last mile for managed Databricks services. The bronze → silver → gold tables (and the Volume) you just built are already the right inputs. Two routes: the no-code **Knowledge Assistant**, or the full-control **Vector Search + Agent Framework**.

# COMMAND ----------

# MAGIC %md
# MAGIC ### 10a. Agent Bricks Knowledge Assistant (no code)
# MAGIC
# MAGIC [Knowledge Assistant](https://docs.databricks.com/aws/en/generative-ai/agent-bricks/knowledge-assistant) is the fastest way to ship a cited Q&A bot over the exact Volume this notebook filled. You point it at the volume and Databricks does the parsing, chunking, embedding, indexing, and serving for you, no pipeline to maintain. It deploys as a Model Serving agent endpoint you can query from anywhere.
# MAGIC
# MAGIC **Set it up against this demo's volume (UI, ~5 min of clicks + ingestion):**
# MAGIC 1. Left nav → **Agents** → **Create Agent** → **Knowledge Assistant**.
# MAGIC 2. Add a knowledge source, set **Type** = **Files in a Volume**.
# MAGIC 3. **Source** = the volume you filled in step 2 of this notebook:
# MAGIC    ```
# MAGIC    /Volumes/<catalog>/<schema>/<volume>   (e.g. the VOLUME_PATH printed in cell 1)
# MAGIC    ```
# MAGIC 4. Give the source a **Name** and a short **Description** (helps the agent decide when to use it), then create the agent.
# MAGIC 5. Whenever you add or change files in the volume, click **Sync** (file sources don't auto-sync; sync is incremental).
# MAGIC
# MAGIC **Good to know:** supports `txt, pdf, md, ppt/pptx, doc/docx`; files > 50 MB are skipped; PDFs/Office docs > 500 pages are skipped (txt/md have no page limit); up to 10 knowledge sources per assistant; the initial build can take up to a few hours.
# MAGIC
# MAGIC **Prefer code?** On a recent `databricks-sdk` you can create it programmatically (preview). Shown for reference, ingestion still runs async:
# MAGIC ```python
# MAGIC from databricks.sdk import WorkspaceClient
# MAGIC from databricks.sdk.service.knowledgeassistants import KnowledgeAssistant
# MAGIC
# MAGIC w = WorkspaceClient()
# MAGIC ka = w.knowledge_assistants.create_knowledge_assistant(
# MAGIC     knowledge_assistant=KnowledgeAssistant(
# MAGIC         display_name="Acme Internal Help",
# MAGIC         description="Answers questions from Acme's internal docs.",
# MAGIC         instructions="Answer using the company docs and cite the source file.",
# MAGIC     )
# MAGIC )
# MAGIC print(ka)   # add the Volume as a knowledge source in the UI, then Sync
# MAGIC ```
# MAGIC
# MAGIC Once your assistant is built, paste its serving-endpoint name into the **`knowledge_assistant_endpoint`** widget at the top and run the next cell to query it live.

# COMMAND ----------

# Query a built Knowledge Assistant endpoint (a Model Serving "agent/v1/responses" agent).
# Set the `knowledge_assistant_endpoint` widget to your KA endpoint name to run this live.
# We call the serving endpoint's REST invocation directly so this works on any SDK version.
def ask_knowledge_assistant(endpoint, question):
    resp = w.api_client.do(
        "POST", f"/serving-endpoints/{endpoint}/invocations",
        body={"input": [{"role": "user", "content": question}]},
    )
    parts = []
    for item in resp.get("output", []):
        for c in item.get("content", []) or []:
            if isinstance(c, dict) and c.get("type") in ("output_text", "text") and c.get("text"):
                parts.append(c["text"])
    return "\n".join(parts) if parts else str(resp)

if not KA_ENDPOINT:
    print("No Knowledge Assistant endpoint set. Build one in the UI (steps above), then put its "
          "endpoint name in the 'knowledge_assistant_endpoint' widget and re-run this cell.")
else:
    for question in [
        "How do I set up the VPN?",
        "I'm a new hire, what should I do in my first week?",
    ]:
        print(f"Q: {question}\n{ask_knowledge_assistant(KA_ENDPOINT, question)}\n{'-'*80}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### 10b. Vector Search + Agent Framework (full control)
# MAGIC
# MAGIC When you want to own the retrieval and the agent logic, build a managed vector index over the gold table with [Mosaic AI Vector Search](https://docs.databricks.com/aws/en/generative-ai/vector-search). A *Delta Sync* index tracks the table for you: continuous mode keeps it current automatically; triggered mode re-syncs on demand or on a schedule, so you're not re-indexing by hand. Then wrap the index as a retrieval tool in the [Agent Framework](https://docs.databricks.com/aws/en/generative-ai/agent-framework/unstructured-retrieval-tools) and deploy behind Model Serving with MLflow tracing.
# MAGIC
# MAGIC The reference code below turns the gold table into a Delta Sync index. It's shown rather than run because a Vector Search endpoint is billed, always-on compute that takes a few minutes to provision. To use it: install the client (`%pip install databricks-vectorsearch`), then run it on a workspace where you're happy to create an endpoint.
# MAGIC
# MAGIC ```python
# MAGIC from databricks.vector_search.client import VectorSearchClient
# MAGIC
# MAGIC vsc = VectorSearchClient()
# MAGIC SOURCE = f"{CATALOG}.{SCHEMA}.docs_chunked_gold"
# MAGIC
# MAGIC # Delta Sync needs Change Data Feed on the source table
# MAGIC spark.sql(f"ALTER TABLE {SOURCE} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")
# MAGIC
# MAGIC # one endpoint can host many indexes; create it once
# MAGIC vsc.create_endpoint_and_wait(name=f"{SCHEMA}_vs_endpoint", endpoint_type="STANDARD")
# MAGIC
# MAGIC index = vsc.create_delta_sync_index_and_wait(
# MAGIC     endpoint_name=f"{SCHEMA}_vs_endpoint",
# MAGIC     index_name=f"{CATALOG}.{SCHEMA}.docs_vs_index",
# MAGIC     source_table_name=SOURCE,
# MAGIC     primary_key="chunk_id",
# MAGIC     embedding_source_column="chunk_text",          # Vector Search computes the vectors
# MAGIC     embedding_model_endpoint_name="databricks-gte-large-en",
# MAGIC     pipeline_type="TRIGGERED",                     # or "CONTINUOUS"
# MAGIC )
# MAGIC
# MAGIC # query it exactly like our NumPy search, but managed and always-on
# MAGIC index.similarity_search(
# MAGIC     query_text="How do I connect to the VPN?",
# MAGIC     columns=["chunk_id", "file_name", "title", "chunk_text"],
# MAGIC     num_results=3,
# MAGIC )
# MAGIC ```
# MAGIC
# MAGIC See the official [RAG data pipeline guide](https://docs.databricks.com/aws/en/generative-ai/tutorials/ai-cookbook/quality-data-pipeline-rag) for the end-to-end version with chunking, evaluation, and deployment.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 11. Clean up (optional)
# MAGIC
# MAGIC Run this to remove everything the demo created. Leave it commented if you want to keep exploring.

# COMMAND ----------

# spark.sql(f"DROP SCHEMA IF EXISTS `{CATALOG}`.`{SCHEMA}` CASCADE")
# print("Cleaned up: schema, volume, and all tables removed.")
print("To clean up, uncomment the DROP SCHEMA line above and re-run this cell.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Recap
# MAGIC
# MAGIC You took a folder of Markdown files and, without leaving your governed workspace, turned them into:
# MAGIC - a **Volume** of raw docs (governed, audited storage)
# MAGIC - **Bronze → Silver → Gold** Delta tables (raw → chunked → embedded)
# MAGIC - working **semantic search** and a grounded **RAG** answer
# MAGIC - a clear path to **Vector Search** and **Knowledge Assistant** for production
# MAGIC
# MAGIC That's Databricks as the backend for an internal knowledge base: your files, your governance, your AI, one platform.
