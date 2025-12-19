from urllib.request import urlopen
from urllib.request import Request
import datetime
import json
from time import sleep
import sys
sys.path.append("/root/research/roscan/roscan/roscan")
from lib.send_request import *
from lib.logger import *
from analysis.github_api.issue import Issue
from analysis.github_api.issue_tracker import IssueTracker
from analysis.github_api.ros_repo import ROSPackage
from analysis.github_api.commit import CommitData
from analysis.github_api.bug_check import *
import csv
import os
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode
import logging
from concurrent.futures import ProcessPoolExecutor, wait, ALL_COMPLETED, FIRST_COMPLETED, as_completed
from typing import Dict


class CompareAnalyzer:
    def __init__(self, owner, name, base_ros:ROSPackage, head_ros:ROSPackage, issues, log):
        self.owner = owner
        self.name = name
        self.base:ROSPackage = base_ros
        self.head:ROSPackage = head_ros
        self.url = ''
        self.base_url = 'https://api.github.com/repos/{owner}/{name}/compare/{base}...{head}'
        self.page = 1
        self.commit_data: Dict[str, CommitData] = {}
        self.set_url(self.owner, self.name, self.base, self.head)
        self.log = log
        self.issues:IssueTracker = issues
        self.analyze_commits()
        
        
    def set_url(self, owner, name, base:ROSPackage, head:ROSPackage):
        if base.release_version:
            base_version = base.release_version
        else:
            base_version = base.vcs_version
        if head.release_version:
            head_version = head.release_version
        else:
            head_version = head.vcs_version
        self.url = self.base_url.format(owner=owner, name=name, base=base_version, head=head_version)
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
        
        
    def commit_file_bugless_check(self, commit_url) -> bool:
        commit_result_with_files = RequestSender.send_request(modify_url_per_page(commit_url))
        commit_files = commit_result_with_files['files']
        if len(commit_files) == 100:
            self.log.info(f'More than 100 comments, please check manually. {commit_url}')
        for commit_file in commit_files:
            commit_file_path = commit_file['filename']
            # if commit_file_path == "splsm_7/msg/SPLSM.msg":
            #     print("debug")
            if is_unlikely_to_have_bug_related_content(commit_file_path):
                continue
            if is_potentially_problematic_file(commit_file_path):
                # bug_type = "commit file bug"
                # bug_information = commit_file_path
                return False
            else:
                self.log.info(f'Unknown file type. {commit_file_path}')
                return False
        
        return True
    
    def related_issue_check(self, commit_url):
        # list pull requests with a commit
        commit_pulls_url = commit_url + '/pulls'
        commit_pulls_result = RequestSender.send_request(modify_url_per_page(commit_pulls_url))
        
        
        bug_commit_pulls = {}
        if len(commit_pulls_result) == 100:
            self.log.info(f'More than 100 comments, please check manually. {commit_pulls_url}')
        # commit issue，issue
        for commit_pull in commit_pulls_result:
            number = str(commit_pull["number"])
            
            if number in self.issues.bug_issues:
                true_issue:Issue = self.issues.issue_dict[number]
                bug_commit_pulls = {}
                bug_commit_pulls[number] = f"bug type: {true_issue.bug_type}, \
                    bug information: {true_issue.bug_information}"
                break
            
            if number in self.issues.bug_related_issues:
                true_issue:Issue = self.issues.issue_dict[number]
                bug_commit_pulls[number] = f"bug type: {true_issue.bug_type}, \
                    bug information: related bug issues{' '.join(true_issue.bug_number)}"
                    
        if bug_commit_pulls:
            bug_type = "issue related bug"
            information_str = json.dumps(bug_commit_pulls)
            bug_information = information_str
            return True, bug_type, bug_information
        
        return False, None, None

    def compare_commit_bug_check(self, key, commit: CommitData):
        if commit.hash_check:
            return key, None, None
        if self.commit_file_bugless_check(commit.commit_url):
            return key, '', ''
        issue_check, bug_type, bug_information = self.related_issue_check(commit.commit_url)
        if issue_check:
            pass
        # messagebug-related
        elif contains_bug_keywords(commit.message):
            bug_type = "commit message bug"
            bug_information = commit.message

        elif commit.comments_count:
            comments_result = RequestSender.send_request(modify_url_per_page(commit.comments_url))
            if len(comments_result) >= 100:
                self.log.info(f'More than 100 comments, please check manually. {commit.comments_url}')
            for comment in comments_result:
                comment_body = comment['body']
                if contains_bug_keywords(comment_body):
                    bug_type = 'commit comment bug'
                    bug_information = comment_body
                    break
        else:
            bug_type = ''
            bug_information = ''
        
        # commit.bug_type = bug_type
        # commit.bug_information = bug_information
        return key, bug_type, bug_information


    def compare_commits_bug_check(self):
        issue_dict_length = len(self.commit_data)
        PROCESS_NUMBER = min(20, issue_dict_length // 2)
        if PROCESS_NUMBER > 0:
            pass
        else:
            PROCESS_NUMBER = 1
        with ProcessPoolExecutor(max_workers=PROCESS_NUMBER) as executor:
            all_task = (executor.submit(self.compare_commit_bug_check, key, value) \
                        for key, value in self.commit_data.items())

            for future in as_completed(all_task):
                # 
                try:
                    data = future.result()
                    if len(data) == 3:
                        if data[1] == None:
                            pass
                        else:
                            self.commit_data[data[0]].bug_type = data[1]
                            self.commit_data[data[0]].bug_information = data[2]
                except Exception as exc:
                    raise RuntimeError("An exception occurred: %s", str(exc))
                finally:
                    pass


    def analyze_commits(self):
        json_data = RequestSender.send_request(self.url)
        # commit
        # commit，
        # 1.commit，，bugfix
        # 2.commit pull request，pull requestlabel()
        # 3.commit  tille, body, comments
        has_more_info = True


        # commit
        # https://api.github.com/repos/eProsima/Fast-DDS/compare/2.1.x...2.10.x?page=1
        # 250 ，250
        while has_more_info:
            if len(json_data['commits']) < 250:
                has_more_info = False
            for commit in json_data['commits']:
                commit_sha = commit['sha']
                commit_url = commit['url']
                message = commit['commit']['message']
                comments_count = commit['commit']['comment_count']
                comments_url = commit['comments_url']
                bug_type = ''
                bug_information = ''
                
                # 
                # commit files commit，，
                # files，files，
                # bool，，bug，commit
                # Parallelization
                # if self.commit_file_bugless_check(commit_url):
                #     continue
                
                # test
                # if commit_sha != 'fa6ebe154d8c818e11cb6b8f1def1eecd7a1ff7f':
                #     continue
                if get_test_mode() and len(self.commit_data.keys()) > 2:
                    break
                
                if len(message) > 4096:
                    self.log.warn(f"message length more than 4096! commit url: {commit_url}\tmessage: {message}")
                    message = message[:4096]

                #  commit 
                self.commit_data[commit_sha] = CommitData(commit_url, message, comments_count, comments_url, bug_type, bug_information)
            

            self.compare_commits_bug_check()

            if has_more_info:
                self.set_url_page()
                json_data = RequestSender.send_request(self.url)
            

    def print_bug_related_compare_commits(self):
        filtered_commit_data = {}
        for commit_sha, commit_data in self.commit_data.items():
            if commit_data['bug_type']:
                filtered_commit_data[commit_sha] = commit_data
                
        json_output = json.dumps(filtered_commit_data, indent=4)
        print(json_output)

    def print_compare_commits(self):
        json_output = json.dumps(self.commit_data, indent=4)
        print(json_output)
    
    
    def print_into_csv(self, filename):
        rows = []
        for commit_id, commit_data in self.commit_data.items():
            if commit_data.bug_type:
                row = [
                    self.base.ros_name,
                    commit_id,
                    commit_data.commit_url,
                    commit_data.message,
                    commit_data.comments_count,
                    commit_data.comments_url,
                    commit_data.bug_type,
                    commit_data.bug_information,
                    self.base.dev_status,
                    self.base.last_update,
                    self.base.ros_url,
                    self.base.vcs_type,
                    self.base.vcs_version,
                    self.base.has_released,
                    self.base.release_version,
                    self.head.dev_status,
                    self.head.last_update,
                    self.head.ros_url,
                    self.head.vcs_type,
                    self.head.vcs_version,
                    self.head.has_released,
                    self.head.release_version
                ]
                rows.append(row)

        # Write to CSV file
        header = [
            "ROS Name",
            "Commit ID",
            "Commit URL",
            "Message",
            "Comments Count",
            "Comments URL",
            "Bug Type",
            "Bug Information",
            "Base Dev Status",
            "Base Last Update",
            "Base ROS URL",
            "Base VCS Type",
            "Base VCS Version",
            "Base Has Released",
            "Base Release Version",
            "Head Dev Status",
            "Head Last Update",
            "Head ROS URL",
            "Head VCS Type",
            "Head VCS Version",
            "Head Has Released",
            "Head Release Version"
        ]

        file_exists = os.path.exists(filename)

        with open(filename, "a+" if file_exists else "w", newline="") as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(header)
            writer.writerows(rows)


if __name__ == "__main__":
    log = init_logging('analyzer.r2r_sql', '/root/research/roscan/roscan/roscan/analysis/github_api/1.log', file_mode='w', level=logging.DEBUG)
    RequestSender.set_logger(log)
    issues = IssueTracker("ros-sports", "r2r_spl", log)
    issues.print_bug_related_issues()
    compare_test = CompareAnalyzer("ros-sports", "r2r_spl", "2.1.0", "4.0.0", issues)
    compare_test.print_compare_commits()
    compare_test.print_into_csv()
    print("==========================*************but-related************************================================")
    compare_test.print_bug_related_compare_commits()
    reverse_compare_test = CompareAnalyzer("ros-sports", "r2r_spl", "2.1.0", "4.0.0", issues)
    compare_test.print_compare_commits()
    print("==========================*************but-related************************================================")
    compare_test.print_bug_related_compare_commits()
    compare_test.print_into_csv()