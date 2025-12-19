'''
    apiissues
    issuetime lineissues
    
'''

from urllib.request import urlopen
from urllib.request import Request
import datetime
import json
from union import UnionFind
from time import sleep
import sys
sys.path.append("/root/research/roscan/roscan/roscan")
from lib.send_request import *
from lib.logger import *
from lib.config import *
from lib.extract_github_url import *
from analysis.github_api.issue import Issue
from bug_check import *
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode
from typing import Any, List, Tuple
from concurrent.futures import ProcessPoolExecutor, wait, ALL_COMPLETED, FIRST_COMPLETED, as_completed, ThreadPoolExecutor


class IssueTracker:
    def __init__(self, owner, name, log):
        self.owner = owner
        self.name = name
        self.bug_labels = []    # githublabels, documentlabel
        self.get_issue_labels()
        self.base_url = 'https://api.github.com/repos/{owner}/{name}/issues?state=all&per_page=100'
        self.url = ''
        self.issue_dict = {}
        self.uf = None
        self.log = log
        self.bug_issues = []    # bug 
        self.bug_related_issues = [] # bugbugissue
        self.page = 1
        self.get_issue_relations()
        
    def get_issue_labels(self):
        url = 'https://api.github.com/repos/{owner}/{name}/labels'.format(owner=self.owner, name=self.name)
        result = RequestSender.send_request(url)
        for label in result:
            # https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/managing-labels
            # github labels ，，documentlabel，labels，
            if label['name'] in ['documentation', 'duplicate', 'enhancement', 'good first issue', 'help wanted', 'invalid', 'question', 'wontfix']:
                break
            self.bug_labels.append(label['name'])


    def set_url(self, owner, name):
        self.url = self.base_url.format(owner=owner, name=name)
        self.set_url_page()
    
    def set_url_page(self):
        parsed_url = urlparse(self.url)
        query_params = parse_qs(parsed_url.query)

        # 
        query_params["page"] = [str(self.page)]
        self.page += 1

        #  URL
        new_query_string = urlencode(query_params, doseq=True)
        self.url = urlunparse(parsed_url._replace(query=new_query_string))
        
    def set_page_with_page(self, page):
        parsed_url = urlparse(self.url)
        query_params = parse_qs(parsed_url.query)

        # 
        query_params["page"] = [str(page)]

        #  URL
        new_query_string = urlencode(query_params, doseq=True)
        self.url = urlunparse(parsed_url._replace(query=new_query_string))

    def is_same_github_repo(self, link):
        link_owner, link_repo = extract_owner_and_name_from_github_api_url(link)
        if link_owner == self.owner and link_repo == self.name:
            return True
        else:
            return False

    def get_related_issues(self, number:str, timeline) -> Tuple[str, List[str]]:

        new_numbers = []
        result = RequestSender.send_request(modify_url_per_page(timeline))
        if len(result) >= 100:
            self.log.info(f'More than 100 comments, please check manually. {timeline}')

        for data in result:
            if 'source' in data:
                source = data['source']
                if 'type' in source and source['type'] == 'issue':
                    #  if source['issue']['repository_url'] in timeline:
                    if self.is_same_github_repo(source['issue']['repository_url']):
                        item = source['issue']
                        new_number = str(item["number"])
                        # return number, new_number
                        new_numbers.append(new_number)
                        self.uf.union(number, new_number)
                else:
                    pass
        
        return number, new_numbers

        
                
    def issue_bug_check(self, issue:Issue):
        
        def set_issue_bug(bug_type, bug_information):
            issue.set_bug_type(bug_type)
            issue.set_bug_information(bug_information)
            issue.own_bug = True
            # issue.bug_number = [issue.number]
            self.bug_issues.append(issue.number)
        
        # label
        # label_bug = False
        for label in issue.labels:
            if label['name'] in self.bug_labels:
                set_issue_bug('issue label bug', label['name'])
                # label_bug = True
                return
                     
        
        # title
        if  contains_bug_keywords(issue.title):
            set_issue_bug('issue title bug', issue.title)
            return
        
        # body
        if contains_bug_keywords(issue.body):
            set_issue_bug('issue body bug', issue.body)
            return
        
        # comments
        if issue.commens_count > 0:
            comments_result = RequestSender.send_request(modify_url_per_page(issue.comments_url))
            if len(comments_result) >= 100:
                self.log.info(f'More than 100 comments, please check manually. {issue.comments_url}')
            for comment in comments_result:
                if contains_bug_keywords(comment['body']):
                    set_issue_bug('issue comment bug', comment['body'])
                    return
                
    # bug
    def set_realted_bug(self):
        for s in self.uf.sets:
            set_issues = [] # set
            set_has_issue = False
            for set_issue in s:
                if set_issue in self.bug_issues:
                    set_has_issue = True
                    set_issues.append(set_issue)
            if set_has_issue:
                self.bug_related_issues.extend(s)
            for set_issue in s:
                if set_issue in self.issue_dict:
                    issue: Issue = self.issue_dict[set_issue]
                    if issue.own_bug:
                        continue
                    issue.related_bug = True
                    issue.bug_number= set_issues
                    issue.set_bug_type('issue bug related')
                else:
                    self.log.info(f"non-exist issue number: {set_issue}")

    def issue_realationship_and_bug_check(self, number, issue: Issue):
        if issue.has_check == True:
            return None, None
        self.issue_bug_check(issue)

        return self.get_related_issues(number, issue.timeline_url)
        


    def issues_realationship_and_bug_check(self):
        issue_dict_length = len(self.issue_dict)
        PROCESS_NUMBER = min(20, issue_dict_length // 2)
        if PROCESS_NUMBER > 0:
            pass
        else:
            PROCESS_NUMBER = 1
        with ThreadPoolExecutor(max_workers=PROCESS_NUMBER) as executor:
            all_task = (executor.submit(self.issue_realationship_and_bug_check, key, value) \
                        for key, value in self.issue_dict.items())

            for task in as_completed(all_task):
                try:
                    data = task.result()
                    if len(data) == 2 and data[0] != None:
                        self.issue_dict[data[0]].has_check = True
                        for new_number in data[1]:
                            self.uf.union(data[0], new_number)
                except Exception as exc:
                    raise RuntimeError("An exception occurred: %s", str(exc))
                finally:
                    pass
                    
    def fetch_issues(self):
        json_obj = RequestSender.send_request(self.url)
        # ，length
        # 50，50， ×
        # ，num
        json_obj_length = len(json_obj)
        # if json_obj_length == 100:
        #     self.set_page_with_page(50)
        #     page_50_obj = RequestSender.send_request(self.url)
        #     page_50_lenght = len(page_50_obj)
        #     if page_50_lenght < 100:
        #         self.uf = UnionFind(50 * 100)
        #     else:
        #         raise ValueError(f"50，: {self.url}")
        # else:
            # self.uf = UnionFind(json_obj_length) 
        issues_count = json_obj[0]['number']
        self.uf = UnionFind(issues_count)

        has_more_info = True
        while has_more_info:
            if json_obj_length != 100:
                has_more_info = False
                
            for item in json_obj:
                number = str(item["number"])
                title = item["title"]
                body = item["body"]
                comments_count = item["comments"]
                comments_url = item["comments_url"]
                timeline_url = item["timeline_url"]
                labels = item["labels"]
                if get_test_mode() and (number != '0'):
                    issue = Issue(number, title, body, comments_count, comments_url, timeline_url, labels)
                    self.issue_dict[number] = issue
                    has_more_info = False
                    continue

                # issue
                # self.get_related_issues(number, timeline_url)
                
                issue = Issue(number, title, body, comments_count, comments_url, timeline_url, labels)
                self.issue_dict[number] = issue
                
                # issuebug
                # self.issue_bug_check(issue)
            self.issues_realationship_and_bug_check()
            
            if has_more_info:
                self.set_url_page()
                json_obj = RequestSender.send_request(self.url)
                json_obj_length = len(json_obj)
            
        # bug related 
        if not get_test_mode():
            self.set_realted_bug()
            

            
    def get_issue_relations(self):
        self.set_url(self.owner, self.name)
        self.fetch_issues()

    def print_issues(self):
        for number, issue in self.issue_dict.items():
            issue_json = json.dumps(issue.__dict__, indent=4)  # Convert issue object to JSON string
            self.log.info(f"Issue Number: {number}")
            self.log.info(issue_json)

        for s in self.uf.sets:
            self.log.info(s)
            
    def print_bug_related_issues(self):
        filtered_commit_data = {}

        for commit_sha, commit_data in self.issue_dict.items():
            if commit_sha in self.bug_related_issues:
                filtered_commit_data[commit_sha] = commit_data
                
        for number, issue in filtered_commit_data.items():
            issue_json = json.dumps(issue.__dict__, indent=4)  # Convert issue object to JSON string
            self.log.info(f"Issue Number: {number}")
            self.log.info(issue_json)

        for s in self.uf.sets:
            self.log.info(s)
        

if __name__ == "__main__":
    log = init_logging('analyzer.r2r_sql', '/root/research/roscan/roscan/1.log', file_mode='w', console=False)
    issue_test = IssueTracker("ros-sports", "r2r_spl", log)
    issue_test.print_issues()
    print("==========================*************but-related************************================================")
    issue_test.print_bug_related_issues()
