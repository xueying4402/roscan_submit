class Issue:
    def __init__(self, number, title, body, comments_count, comments_url, timeline_url, labels):
        self.number = number
        self.title = title
        self.body = body
        self.commens_count = comments_count
        self.comments_url = comments_url
        self.timeline_url = timeline_url
        self.labels = labels
        self.has_check = False
        self.own_bug = False    # bug label
        self.related_bug = False    # bug labelissue
        self.bug_number = []    # ，related
        self.bug_type = ''
        self.bug_information = ''

    def set_bug_type(self, bug_type):
        self.bug_type = bug_type

    def set_bug_information(self, bug_information):
        self.bug_information = bug_information