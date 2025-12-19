# run.py
from parse_with_llm.base.types import CommitFetcher, CommitProcessor, ResultHandler, BaseEngine
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from roscan.analysis.rag_commit_classification.my_plugins.git_fetch import GitHubFetcher
from roscan.analysis.rag_commit_classification.my_plugins.rag_processor import RAGProcessor
from roscan.analysis.rag_commit_classification.my_plugins.rag_handler import CSVLoaderHandler
from roscan.analysis.repo_analysis.invoke_llm import get_llm_key, get_llm_key_for_gpt4
from rag_engine import RAGAnalyzerEngine
from parse_with_llm.config import load_config
from parse_with_llm.registry import get_component, auto_import_internal_plugins
from parse_with_llm.util.importer import import_class_from_config, import_func_from_config
from retrieval import build_faiss_index, load_commit_data

auto_import_internal_plugins()
config = load_config()
vector_dim = config.get("VECTOR_DIM", 1536)

fetcher_cls = get_component("fetcher", config["fetcher"])
processor_cls = get_component("processor", config["processor"])
handler_cls = get_component("handler", config["handler"])
engine_cls:BaseEngine = import_class_from_config(config["engine"])

fetcher = fetcher_cls()
processor = processor_cls(**config.get("processor_args", {}))
handler:ResultHandler = handler_cls(**config.get("handler_args", {}))
# build faiss index
commit_data =  load_commit_data(data_path=config["data_path"])
rag_index = build_faiss_index(commit_data, get_llm_key(), VECTOR_DIM=vector_dim)
middleware_confs = config.get("middleware", []) or []
middlewares = [import_class_from_config(m)() for m in middleware_confs]
validator_fn = import_func_from_config(config["validator"]) if "validator" in config else None

engine = engine_cls(fetcher, processor, handler, rag_index, middleware=middlewares, validator=validator_fn)
try:
    engine.run()
finally:
    if hasattr(handler, "finalize"):
        handler.finalize()
