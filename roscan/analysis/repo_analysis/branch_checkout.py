import subprocess
from pydriller import RepositoryMining

def switch_to_release_version(ros_name: str, release_version: str, repo_path: str) -> None:

    # 
    checkout_command = f"git -C {repo_path} checkout {release_version}"

    # 
    result = subprocess.run(checkout_command, shell=True, capture_output=True, text=True)

    if result.returncode == 0:
        # 
        print(f"Switched {ros_name} to release version {release_version}")
        
        # 
        current_branch_command = f"git -C {repo_path} rev-parse --abbrev-ref HEAD"
        current_branch_result = subprocess.run(current_branch_command, shell=True, capture_output=True, text=True)
        current_branch = current_branch_result.stdout.strip()
        print("Current branch:", current_branch)
    else:
        # 
        print(f"Failed to switch {ros_name} to release version {release_version}:", result.stderr)

def switch_to_vcs_version(ros_name: str, target_version: str, repo_path: str) -> None:

    # 
    checkout_command = f"git -C {repo_path} checkout {target_version}"

    # 
    result = subprocess.run(checkout_command, shell=True, capture_output=True, text=True)

    if result.returncode == 0:
        # 
        print(f"Switched {ros_name} to csv+version {target_version}")

        # 
        current_branch_command = f"git -C {repo_path} rev-parse --abbrev-ref HEAD"
        current_branch_result = subprocess.run(current_branch_command, shell=True, capture_output=True, text=True)
        current_branch = current_branch_result.stdout.strip()
        print("Current branch:", current_branch)
    else:
        # 
        print(f"Failed to switch {ros_name} to csv+version {target_version}:", result.stderr)

#  git 
# def get_file_commit_history(repo_path: str, branch: str, file_path: str):
#     #  commit ，
#     result = subprocess.run(
#         ["git", "-C", repo_path, "log", branch, "--follow", "--pretty=format:%H", "--", file_path],
#         capture_output=True, text=True, check=True
#     )
#     commit_hashes = result.stdout.splitlines()
#     return commit_hashes

# def get_diff_at_commit(repo_path: str, commit_hash: str):
#     result = subprocess.run(
#         ['git', '-C', repo_path, 'show', commit_hash],
#         capture_output=True, text=True, check=True
#     )
#     return result.stdout


# def get_commit_history(ros_name: str, branch_name: str, repo_path: str, file_path: str):
#     # 
#     switch_to_csv_version(ros_name, branch_name, repo_path)
    
#     # ， commit 
#     commit_list = get_file_commit_history(repo_path, branch_name, file_path)

#     # hash

#     return 


