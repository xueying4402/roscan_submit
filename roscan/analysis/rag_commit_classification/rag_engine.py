from parse_with_llm.base.types import CommitFetcher, CommitProcessor, ResultHandler, BaseEngine
from parse_with_llm.middleware.manager import MiddlewareManager
from parse_with_llm.base.item import CommitItem
from llama_index.core.indices.vector_store import VectorStoreIndex


class RAGAnalyzerEngine(BaseEngine):
    def __init__(self, fetcher: CommitFetcher, processor: CommitProcessor, handler: ResultHandler, rag: VectorStoreIndex,
                 middleware: list = None, validator=None):
        self.fetcher = fetcher
        self.processor = processor
        self.handler = handler
        self.middleware = MiddlewareManager(middleware or [])
        self.validator = validator
        self.rag = rag

    def run(self):
        for item in self.handler.get_items():  # ✅  handler 
            try:
                self.middleware.before_fetch(item)
                item = self.fetcher.fetch(item)
                item = self.processor.analyze(item, self.rag)
                self.middleware.after_process(item)
                if self.validator:
                    self.validator(item)
            except Exception as e:
                item.error_info = str(e)
                self.middleware.on_error(item, e)
            finally:
                self.handler.save(item)  # ✅ 