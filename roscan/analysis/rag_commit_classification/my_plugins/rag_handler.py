from parse_with_llm.base.types import ResultHandler
from my_item import MyCommitItem
from parse_with_llm.registry import register
import pandas as pd
import json


@register("handler", "rag_handler")
class CSVLoaderHandler(ResultHandler):
    def __init__(self, path="data/commits.csv", iterator=True):
        super().__init__(path)  # ✅ 
        self.iterator_mode = iterator
        self.df = pd.read_csv(path)

        self.index_map = {
            row["Commit ID"]: idx for idx, row in self.df.iterrows()
        }

        for col in ["Git Diff", "GPT File List", "System-level communication Related?",
                    "Scope", "GPT Analysis", "GPT LLM Raw Result"]:
            if col not in self.df.columns:
                self.df[col] = ""
                self.df[col] = self.df[col].astype(str)

        self.items = None
        if not self.iterator_mode:
            self.items = [
                MyCommitItem(
                    commit_id=row["Commit ID"],
                    commit_url=row["Commit URL"],
                    commit_message=row["Message"]
                ) for _, row in self.df.iterrows()
            ]

    def get_items(self):
        if self.iterator_mode:
            for _, row in self.df.iterrows():
                yield MyCommitItem(
                    commit_id=row["Commit ID"],
                    commit_url=row["Commit URL"],
                    commit_message=row["Message"]
                )
        else:
            return self.items

    def save(self, item: MyCommitItem):
        idx = self.index_map.get(item.commit_id)
        if idx is not None:
            self.df.at[idx, "GPT Git Diff"] = item.git_diff
            self.df.at[idx, "GPT File List"] = ", ".join(item.file_list or [])
            self.df.at[idx, "System-level communication Related?"] = item.llm_result.get("related", "") if item.llm_result else ""
            self.df.at[idx, "Scope"] = item.llm_result.get("scope", "") if item.llm_result else ""
            self.df.at[idx, "GPT Analysis"] = item.llm_result.get("analysis", "") if item.llm_result else ""
            self.df.at[idx, "GPT LLM Raw Result"] = json.dumps(item.llm_result or {}, ensure_ascii=False)
            self.df.at[idx, "Error Info"] = item.error_info or ""

    def finalize(self):
        self.df.to_csv(self.path, index=False)
