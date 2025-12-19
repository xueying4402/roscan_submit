from parse_with_llm.base.types import CommitProcessor
from my_item import MyCommitItem
from parse_with_llm.registry import register
from parse_with_llm.util.prompt_loader import load_prompt
from roscan.analysis.repo_analysis.invoke_llm import get_llm_key, get_llm_key_for_gpt4
import random
from openai import OpenAI
import re
import json
from retrieval import retrieve_similar_commits


@register("processor", "rag_processor")
class RAGProcessor(CommitProcessor):
    def __init__(self, api_keys=None, base_url=None, prompt_path=None, top_k=3):
        self.api_keys = api_keys or []
        self.base_url = base_url

        prompts = load_prompt(prompt_path or "")
        self.system_prompt = prompts.get("system_prompt", "")
        self.user_prompt = prompts.get("user_prompt", "")
        self.top_k = top_k

    def analyze(self, item: MyCommitItem, rag) -> MyCommitItem:
        key = random.choice(self.api_keys) if self.api_keys else "no-key"
        
        similar_commits = retrieve_similar_commits(item.commit_message, item.git_diff, rag, get_llm_key(), top_k=3)
        while len(similar_commits) < 3:
            similar_commits.append(" ")

        user_prompt = self.user_prompt.format(
            commit_message=item.commit_message,
            git_diff=item.git_diff,
            similar_commits_1= similar_commits[0],
            similar_commits_2= similar_commits[1],
            similar_commits_3= similar_commits[2]
        )
        
        client = OpenAI(api_key=key,
                        base_url=self.base_url)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            stream=False
        )
        answer = response.choices[0].message.content
        json_str = re.sub(r'^```json|```$', '', answer.strip())
        llm_json = json.loads(json_str)
        item.llm_result = llm_json

        return item
