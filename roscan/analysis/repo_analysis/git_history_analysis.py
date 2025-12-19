from analysis.repo_analysis.szz.abstract_szz import ImpactedFile
from analysis.github_api.ros_repo import ROSPackage
from analysis.repo_analysis.branch_checkout import *
from analysis.repo_analysis.git_commands import *
from analysis.repo_analysis.analyze_diff_file import *
from analysis.repo_analysis.redebug_aid import *
from lib.extract_github_url import *
import subprocess
import os
from typing import List, Tuple

def analysis_head_first(repo_path, merge_base_commit, imp_file:ImpactedFile):
    file_in_merge_base_commit = show_file_in_commit(repo_path, merge_base_commit, imp_file.match_file_repo_path)
    if file_in_merge_base_commit == None:
        return True
    
    function_in_file_bool = imp_file.match_func_repo_name in file_in_merge_base_commit
    return function_in_file_bool == False



# merge_base_commit，
# merge_base_commit，base/，/commit
# merge_base_commit，/head，commit
def get_commit_history(base_version: ROSPackage, head_version: ROSPackage, repo_dir_path: str, imp_file: ImpactedFile, merge_base_commit: str, patch: patchloader.PatchLoader, lastest_commit_hash: str):
    repo_path = os.path.join(repo_dir_path, 'target_repo')

    # merge_base_commit， base
    need_analysis_head_first = analysis_head_first(repo_path, merge_base_commit, imp_file)
    if need_analysis_head_first:
        head_commit_history_list = get_file_commit_history(repo_path, head_version.ros_name, head_version.vcs_version, imp_file.match_file_repo_path, merge_base_commit, lastest_commit_hash)
        for commit_hash in head_commit_history_list:
            if commit_hash[0] == merge_base_commit or commit_hash == lastest_commit_hash:
                continue
            switch_to_vcs_version(head_version.ros_name, head_version.vcs_version, repo_path)
            if commit_hash[1] == 'M':
                diff_data = diff_file_in_commit(repo_path, commit_hash[0], imp_file.file_path)
                function_rename_in_commit = rename_func_in_commit(diff_data, imp_file)
                if function_rename_in_commit == 'NEWFUNC':
                    imp_file.sim_match = True
                    imp_file.sim_match_line_candidate = ['The content is not in this branch']
                    break
                elif function_rename_in_commit:
                    print(f"old function name: {imp_file.patch_info.function_sig}\nnew funtion name: {imp_file.match_func_repo_name}")
                    switch_to_vcs_version(base_version.ros_name, base_version.vcs_version, repo_path)
                    is_adequate = possible_adequate(imp_file, patch, only_lines=True)
                    if is_adequate:
                        break
            elif commit_hash[1].startswith('R'):
                # rename
                diff_data = get_diff_commit(repo_path, commit_hash[0])
                file_rename_with_func: bool = rename_file_in_commit(diff_data, imp_file)
                if file_rename_with_func:
                    switch_to_vcs_version(base_version.ros_name, base_version.vcs_version, repo_path)
                    file_in_merge_base_commit = show_file_in_commit(repo_path, merge_base_commit, imp_file.match_file_repo_path)
                    # merge base commit，
                    if file_in_merge_base_commit != None:
                        # pathname
                        temp_match_file, temp_match_name = imp_file.match_file_repo_path, imp_file.match_func_repo_name
                        trace_file_change_after_merge_commit(base_version, head_version, repo_dir_path, imp_file, merge_base_commit, patch, lastest_commit_hash)
                        imp_file.match_file_repo_path, imp_file.match_func_repo_name = temp_match_file, temp_match_name
                    is_adequate = possible_adequate(imp_file, patch, only_lines=True)
                    if is_adequate:
                        break
            elif commit_hash[1] == 'A':
                diff_data = get_diff_commit(repo_path, commit_hash[0])
                new_file_diff_data = diff_file_in_commit(repo_path, commit_hash[0], imp_file.file_path)
                file_split_in_commit = split_file_in_commit(diff_data, new_file_diff_data, imp_file)
                if file_split_in_commit == 'NEWFILE':
                    imp_file.sim_match = True
                    imp_file.sim_match_line_candidate = ['The content is not in this branch']
                    break
                elif file_split_in_commit:
                    switch_to_vcs_version(base_version.ros_name, base_version.vcs_version, repo_path)
                    is_adequate = possible_adequate(imp_file, patch, only_lines=True)
                    if is_adequate:
                        break
                    else:
                        raise RuntimeError(f"FileChangeError:: Something error in file {imp_file.file_path} with name status {commit_hash[1]} in commit {commit_hash[0]} base version:{base_version.vcs_version} and head version:{head_version.vcs_version}")
            elif commit_hash[1] == 'C':
                continue
            else:
                raise RuntimeError(f"NameStatusError:: Something error in file {imp_file.file_path} with name status {commit_hash[1]} in commit {commit_hash[0]} base version:{base_version.vcs_version} and head version:{head_version.vcs_version}")
    else:
        trace_file_change_after_merge_commit(base_version, head_version, repo_dir_path, imp_file, merge_base_commit, patch, lastest_commit_hash)
    
    # hash
    return 


def trace_file_change_after_merge_commit(base_version: ROSPackage, head_version: ROSPackage, repo_dir_path: str, imp_file: ImpactedFile, merge_base_commit: str, patch: patchloader.PatchLoader, lastest_commit_hash: str):
    repo_path = os.path.join(repo_dir_path, 'target_repo')
        
    base_commit_history_list = get_file_commit_history(repo_path,  head_version.ros_name, base_version.vcs_version, imp_file.match_file_repo_path, merge_base_commit, lastest_commit_hash, base_mode=True)
    for commit_hash in base_commit_history_list:
        if commit_hash[0] == merge_base_commit or commit_hash == lastest_commit_hash:
            continue
        switch_to_vcs_version(base_version.ros_name, base_version.vcs_version, repo_path)
        if commit_hash[1] == 'M':
            # ，
            diff_data = diff_file_in_commit(repo_path, commit_hash[0], imp_file.file_path)
            function_rename_in_commit: bool = rename_func_in_commit(diff_data, imp_file, check_old=True)
            if function_rename_in_commit == 'NEWFUNC':
                imp_file.sim_match = True
                imp_file.sim_match_line_candidate = ['The content is not in this branch']
                break
            elif function_rename_in_commit:
                print(f"old function name: {imp_file.patch_info.function_sig}\nnew funtion name: {imp_file.match_func_repo_name}")
                switch_to_vcs_version(base_version.ros_name, base_version.vcs_version, repo_path)
                is_adequate = possible_adequate(imp_file, patch, only_lines=True)
                if is_adequate:
                    break
        elif commit_hash[1].startswith('R'):
            print("Base branch with name-status 'R'")
            diff_data = get_diff_commit(repo_path, commit_hash[0])
            file_rename_with_func: bool = rename_file_in_commit(diff_data, imp_file)
            if file_rename_with_func:
                pass
        elif commit_hash[1] == 'D':
            diff_data = get_diff_commit(repo_path, commit_hash[0])
            file_rename_with_func = rename_file_in_commit_for_base(diff_data, imp_file)
            if file_rename_with_func == "DELFILE":
                imp_file.sim_match = True
                imp_file.sim_match_line_candidate = ['The content has removed in this branch']
                break
            elif file_rename_with_func == False:
                continue
            else:
                # ，，commit 'name-status''D'commit
                trace_file_change_after_merge_commit(base_version, head_version, repo_dir_path, imp_file, commit_hash[0], patch, lastest_commit_hash)
        elif commit_hash[1] == 'A':
            print("Base branch with name-status 'A'")
            diff_data = get_diff_commit(repo_path, commit_hash[0])
            new_file_diff_data = diff_file_in_commit(repo_path, commit_hash[0], imp_file.file_path)
            file_split_in_commit: bool = split_file_in_commit(diff_data, new_file_diff_data, imp_file)
            if file_split_in_commit:
                is_adequate = possible_adequate(imp_file, patch, only_lines=True)
                if is_adequate:
                    break
                else:
                    raise RuntimeError(f"FileChangeError:: Something error in file {imp_file.file_path} with name status {commit_hash[1]} in commit {commit_hash[0]} base version:{base_version.vcs_version} and head version:{head_version.vcs_version}")
        elif commit_hash[1] == 'C':
            continue
        else:
            raise RuntimeError(f"NameStatusError:: Something error in Base branch in file {imp_file.file_path} with name status {commit_hash[1]} in commit {commit_hash[0]} base version:{base_version.vcs_version} and head version:{head_version.vcs_version}")
    


if __name__ == "__main__":
    print(show_file_in_commit('/root/research/roscan/roscan/0822/ros2/rclcpp/target_repo', 'c24e485084f421292734ebf6b63f1a105a2c7602', 'rclcpp_lifecycle/include/rclcpp_lifecycle/state.hpp'))
