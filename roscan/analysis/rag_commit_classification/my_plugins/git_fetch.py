from parse_with_llm.base.types import CommitFetcher
from my_item import MyCommitItem
from parse_with_llm.registry import register
from parse_with_llm.util.github_request import RequestSender

@register("fetcher", "gitdiff")
class GitHubFetcher(CommitFetcher):
    def fetch(self, item: MyCommitItem) -> MyCommitItem:
        """ GitHub commit ， commit message, diff, """
        commit_data = RequestSender.send_request(item.commit_url)
        commit_message = commit_data.get("commit", {}).get("message", "")
        files_changed = [file["filename"] for file in commit_data.get("files", [])]

        #  (diff)
        diffs = []
        for file in commit_data.get("files", []):
            if "patch" in file:
                diffs.append(f"File: {file['filename']}\n{file['patch']}")
        git_diff = "\n\n".join(diffs)
        
        item.commit_message = commit_message
        item.file_list = files_changed
        item.git_diff = git_diff
        
        return item

