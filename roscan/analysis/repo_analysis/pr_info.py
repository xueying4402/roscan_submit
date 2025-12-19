from lib.extract_github_url import *
from lib.send_request import RequestSender
from lib.config import *

def convert_pulls_to_issues(url):
    if not isinstance(url, str):
        raise ValueError("The provided URL must be a string.")
    
    #  'pulls'
    new_url = re.sub(r'(/repos/[^/]+/[^/]+)/pulls(/.*)', r'\1/issues\2', url)
    
    return new_url



def get_related_issue_info(commit_url):
    prompt_message = ''
    
    #  commit 
    commit_result = RequestSender.send_request(commit_url)
    commit_message = commit_result['commit']['message']
    
    #  commit message
    for line in commit_message.splitlines():
        line = line.strip()
        # ， Signed-off-by、Co-authored-by
        if re.match(r'^(Signed-off-by|Co-authored-by):', line):
            continue  # 

        #  cherry-picked 
        cherry_pick_match = re.match(r'^\(cherry picked from commit (\w+)', line)
        if cherry_pick_match:
            pass
        else:
            # 
            if line.strip() != '':
                prompt_message += line + '\n'
    
    return prompt_message

    # commit comment infomation
    comment_count = commit_result['commit']['comment_count']
    if comment_count > 0:
        comments_result = RequestSender.send_request(modify_url_per_page(commit_result['comments_url']))

    # commit issue infomation
    commit_pulls_url = commit_url + '/pulls'
    commit_pulls_result = RequestSender.send_request(modify_url_per_page(commit_pulls_url))
    has_more_pull = True

    while has_more_pull:
        if len(commit_pulls_result) > 1:
            print(f"OneCommitHasMoreThanOnePulls Error: {commit_pulls_url}")
        if len(commit_pulls_result) < 100:
            has_more_pull = False
        for commit_pull in commit_pulls_result:
            number = str(commit_pull["number"])

            number_pull_url = commit_pull['url']
            number_issue_url = convert_pulls_to_issues(number_pull_url)

            number_pull_result = RequestSender.send_request(number_issue_url)

            # issue/pullcomments， review comments，，diff_hunk，
            #  comments issues/number/comments, comments
            

    return prompt_message


if __name__ == '__main__':
    commit_url = 'https://api.github.com/repos/ros2/rclcpp/commits/82a8dba6c3e122c02b1d65916be65d80dfd95eea'
    print(get_related_issue_info(commit_url))

    
    