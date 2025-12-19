from analysis.repo_analysis.branch_checkout import *
from lib.extract_github_url import *
import subprocess
import os
from typing import List, Tuple


def parse_git_log_output(log_output: str) -> List[Tuple[str, str]]:
    """
     git log ，。
    
    :param log_output: git log 。
    :return:  (commit_hash, status) 。
    """
    commit_history = []
    if log_output == '':
        return commit_history
    lines = log_output.strip().split('\n')
    
    for i in range(0, len(lines), 3):
        commit_hash = lines[i].strip()
        status_and_path = lines[i+1].strip()
        status = status_and_path[0]  # 
        file_path = status_and_path[2:]  # ， 'M\t'  'A\t'
        commit_history.append((commit_hash, status))
    
    return commit_history

#  git 
def get_file_commit_history(repo_path: str, ros_name:str, branch: str, file_path: str, merge_base_commit: str, lastest_commit_hash:str, base_mode=False):
    # commie
    #  commit ，
    # head branch, merge_base_commitpatch commit，base branch, merge_base_commit  branch HEAD
    switch_to_vcs_version(ros_name, branch, repo_path)
    if base_mode:
        commit_two_dot = merge_base_commit + '..'
        cmd = ["git", "-C", repo_path, "log", commit_two_dot, "--follow", "--pretty=format:%H", "--name-status", "--reverse", "--", file_path]
    else:
        commit_two_dot = merge_base_commit + ".." + lastest_commit_hash
        cmd = ["git", "-C", repo_path, "log", commit_two_dot, "--follow", "--pretty=format:%H", "--name-status", "--", file_path]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True, text=True, check=True
        )
    except subprocess.CalledProcessError as e:
        print(f"get_file_commit_history Error: {e} cmd: {' '.join(cmd)}")
    return parse_git_log_output(result.stdout)

def get_diff_at_commit(repo_path: str, commit_hash: str):
    result = subprocess.run(
        ['git', '-C', repo_path, 'show', commit_hash],
        capture_output=True, text=True, check=True
    )
    return result.stdout

def show_file_in_commit(repo_path, commit_hash, file_path):
    """
    。

    :param repo_path: Git 。
    :param commit_hash: 。
    :param file_path: 。
    :return: 。
    """
    try:
        #  git show 
        command = ['git', 'show', f'{commit_hash}:{file_path}']

        #  subprocess 
        result = subprocess.run(command, cwd=repo_path, text=True, capture_output=True, check=True)

        # 
        return result.stdout
    except subprocess.CalledProcessError as e:
        # ，
        return None
    
def diff_file_in_commit(repo_path, commit_hash, file_path):
    """
    。

    :param repo_path: Git 。
    :param commit_hash: 。
    :param file_path: 。
    :return: 。
    """
    try:
        #  git diff 
        command = ['git', 'diff', f'{commit_hash}^!', '--', file_path]

        #  subprocess 
        result = subprocess.run(command, cwd=repo_path, text=True, capture_output=True, check=True)

        # 
        return result.stdout
    except subprocess.CalledProcessError as e:
        # ，
        return None
    
def get_diff_commit(repo_path, commit_hash):
    """
    。

    :param repo_path: Git 。
    :param commit_hash: 。
    :param file_path: 。
    :return: 。
    """
    try:
        #  git diff 
        command = ['git', 'diff', f'{commit_hash}^!']

        #  subprocess 
        result = subprocess.run(command, cwd=repo_path, text=True, capture_output=True, check=True)

        # 
        return result.stdout
    except subprocess.CalledProcessError as e:
        # ，
        return None
    
# 
def get_diff_file(repo_dir_path: str, owner, name, commit_hash):
    diff_dir_path = os.path.join(repo_dir_path, 'commit_hash')
    diff_file_path = os.path.join(diff_dir_path, commit_hash + '.diff')
    diff_file_url = set_commit_api_url(owner, name, commit_hash)
    if not os.path.exists(diff_dir_path):
        os.makedirs(diff_dir_path)
    if not os.path.exists(diff_file_path):
        result = RequestSender.send_diff_request(diff_file_url)
        with open(diff_file_path, mode='w', encoding='utf-8') as file:
            file.write(result)
        return result
    else:
        # 
        with open(diff_file_path, mode='r', encoding='utf-8') as file:
            return file.read()    


def get_merge_base_commit(base_version: ROSPackage, head_version: ROSPackage, repo_path: str):
    # GitHub
    if repo_path is None:
        return None
    
    # 
    git_command = ['git', '-C', repo_path, 'merge-base', base_version.vcs_version, head_version.vcs_version]
    
    try:
        # Gitmerge-base commitSHA
        merge_base_commit_sha = subprocess.check_output(git_command).strip().decode('utf-8')
        return merge_base_commit_sha
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"MergeBaseIdentifyError: Failed to identify merge base commit in comparing {base_version.vcs_version} with {head_version.vcs_version} in {base_version.github_url}.")