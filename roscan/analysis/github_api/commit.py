class CommitData:
    def __init__(self, commit_url, message, comments_count, comments_url, bug_type, bug_information):
        self.commit_url = commit_url
        self.message = message
        self.comments_count = comments_count
        self.comments_url = comments_url
        self.bug_type = bug_type
        self.bug_information = bug_information
        self.hash_check = False