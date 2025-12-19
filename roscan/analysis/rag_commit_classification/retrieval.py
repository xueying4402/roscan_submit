from __future__ import annotations

import faiss
import json
from llama_index.core.indices.vector_store import VectorStoreIndex
from llama_index.core.schema import Document
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
from llama_index.legacy.storage import StorageContext
from llama_index.core.settings import Settings
from llama_index.legacy.vector_stores.faiss import FaissVectorStore
from llama_index.legacy import load_index_from_storage
import pandas as pd
import openai

import hashlib
from pathlib import Path
from typing import Optional

def load_commit_data(data_path):
    with open(data_path, "r", encoding="utf-8") as f:
        return pd.read_csv(data_path)

def _stable_doc_id(item, text: str, id_col: Optional[str] = None) -> str:
    if id_col and id_col in item and item[id_col]:
        return str(item[id_col])

    for k in ("Commit", "CommitHash", "Hash", "SHA", "sha", "commit", "commit_hash"):
        if k in item and item[k]:
            return str(item[k])

    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def build_faiss_index(
    commit_data,
    key: str,
    persist_dir: str = "./rag_store",
    VECTOR_DIM: int = 1536,
    api_base: str = "https://api.openai.com/v1",
    embedding_model: str = "text-embedding-ada-002",
    id_col: Optional[str] = None,
) -> VectorStoreIndex:
    persist_path = Path(persist_dir)
    persist_path.mkdir(parents=True, exist_ok=True)

    faiss_path = persist_path / "faiss.index"
    manifest_path = persist_path / "manifest.json"

    embed_model = OpenAIEmbedding(
        model=embedding_model,
        api_key=key,
        api_base=api_base,
    )
    Settings.embed_model = embed_model

    if manifest_path.exists():
        try:
            existing_ids = set(json.loads(manifest_path.read_text(encoding="utf-8")))
        except Exception:
            existing_ids = set()
    else:
        existing_ids = set()

    if faiss_path.exists() and (persist_path / "docstore.json").exists():
        faiss_index = faiss.read_index(str(faiss_path))
        vector_store = FaissVectorStore(faiss_index=faiss_index)
        storage_context = StorageContext.from_defaults(
            persist_dir=str(persist_path),
            vector_store=vector_store,
        )
        openai.api_key=key
        openai.base_url=api_base
        index = load_index_from_storage(storage_context)
    else:
        faiss_index = faiss.IndexFlatL2(VECTOR_DIM)
        vector_store = FaissVectorStore(faiss_index=faiss_index)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)

        index = VectorStoreIndex(
            nodes=[],
            storage_context=storage_context,
            embed_model=embed_model,
        )

    new_docs = []
    for _, row in commit_data.iterrows():
        text = f"Commit Message: {row['Message']}\nDiff File: {row['Git Diff']}"
        doc_id = _stable_doc_id(row, text, id_col=id_col)

        if doc_id in existing_ids:
            continue

        new_docs.append(
            Document(
                text=text,
                metadata={"label": row.get("Label")},
                doc_id=doc_id,
            )
        )

    for doc in new_docs:
        index.insert(doc)
        existing_ids.add(doc.doc_id)

    index.storage_context.persist(persist_dir=str(persist_path))
    faiss.write_index(index.storage_context.vector_store._faiss_index, str(faiss_path))
    manifest_path.write_text(json.dumps(sorted(existing_ids), ensure_ascii=False, indent=2), encoding="utf-8")

    return index

def retrieve_similar_commits(new_commit_message, new_diff_file, index:VectorStoreIndex, key, top_k=3):
    query_text = f"Commit Message: {new_commit_message}\nDiff File: {new_diff_file}"
    client = OpenAI(model="gpt-4o-mini")
    query_engine = index.as_query_engine(llm=client, similarity_top_k=top_k)
    results = query_engine.query(query_text)  #  commit
    return [node.node.text for node in results.source_nodes[:top_k]]
