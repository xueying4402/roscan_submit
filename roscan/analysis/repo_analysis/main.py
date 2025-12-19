import csv
import subprocess
from lib.send_request import *
from lib.logger import *
import os
from lib.extract_github_url import *
from analysis.redebug import redebug_config
from analysis.redebug import sourceloader, reporter, common
from analysis.repo_analysis.branch_checkout import *
from analysis.repo_analysis.redebug_aid import *
from analysis.repo_analysis.deszz import RepoSZZ
from analysis.repo_analysis.block_candidata import *
from analysis.repo_analysis.git_history_analysis import *
from analysis.repo_analysis.szz.abstract_szz import ImpactedFile
from analysis.repo_analysis.pr_info import *
from analysis.github_api.ros_repo import ROSPackage
from analysis.repo_analysis.format_output import *
from analysis.repo_analysis.prompt_output import *
from analysis.repo_analysis.llm_to_identify_block import *
from analysis.repo_analysis.rule import *
import traceback
from typing import Callable, Dict, List, Any
import argparse


shortest_token_num = sys.maxsize
invoke_count = 0


def find_candidate_commit(base_result_dir, ros_name, important_git_commit, release_version, vcs_version, only_redebug=False):
    # if "e5d13a2478154da5fcbc6b9f2ea1d880902647cf" not in important_git_commit:
    # if "e5d13a2478154da5fcbc6b9f2ea1d880902647cf" not in important_git_commit or \
    #     vcs_version != "humble":
    #     return False, ""

    print(f"check {important_git_commit}")

    owner, name, commit_hash = extract_github_info(important_git_commit)
    diff_file_url = set_commit_api_url(owner, name, commit_hash)
    diff_file_path = os.path.join(base_result_dir, owner, name, 'commit_hash', commit_hash + '.diff')
    diff_dir_path = os.path.dirname(diff_file_path)
    repo_dir_path = os.path.dirname(diff_dir_path)
    clone_path = os.path.join(repo_dir_path, 'target_repo')

    output_file = os.path.join(base_result_dir, 'html', commit_hash+'.html')

    repo_url = f"https://github.com/{owner}/{name}"
    # mark by xvv: clone_path，target_repo
    repo_versions = RepoSZZ(repo_full_name='target_repo', repo_url=repo_url, repos_dir=repo_dir_path)
        
    # 
    if release_version:
        switch_to_release_version(ros_name, release_version, clone_path)
    else:
        switch_to_vcs_version(ros_name, vcs_version, clone_path)


    # redebug，
    if only_redebug:
        # commitdiff
        if not os.path.exists(diff_dir_path):
            os.makedirs(diff_dir_path)
        result = RequestSender.send_diff_request(diff_file_url)
        with open(diff_file_path, mode='w', encoding='utf-8') as file:
            file.write(result)
        
        print(f"{diff_file_path} has written!!!")

        command = ["/root/.virtualenvs/roscan/bin/python", '/root/research/roscan/roscan/roscan/analysis/redebug/redebug.py', diff_file_path, clone_path,\
                '-o', output_file, "-n", "3"]
        
        print(f"command: {' '.join(command)}")

        result = subprocess.run(command, capture_output=True, text=True)

        if result.returncode == 0:
            # 
            print("Script executed successfully.")
            print("Script output:", result.stdout)
        else:
            # 
            print("Failed to execute the script.")
            print("Script output:", result.stdout)
            print("Error message:", result.stderr)

        return True, result.stdout
            
    else:
        redebug_config.set_ngram_size(1)
        redebug_config.set_magic_cookie()
        imp_files, patch = repo_versions.get_impacted_files(diff_file_path, diff_file_url)
        # ：
        source = sourceloader.SourceLoader()
        patch_length = len(imp_files)
        nmatch = 0
        # ngram_size，hash
        # redebug_config.set_ngram_size(3)
        for index in range(0, patch_length):
            # 
            compare_path = os.path.join(clone_path, imp_files[index].file_path)
            # temp_nmatch 
            temp_nmatch, temp_line_match = source.traverse(source_path=compare_path, patch=patch, specific_patch=index)
            imp_files[index].repo_path = clone_path
            imp_files[index].match_file_repo_path_traces.append(imp_files[index].file_path)
            imp_files[index].match_file_repo_path = imp_files[index].file_path
            imp_files[index].block_match_num = temp_nmatch - nmatch
            imp_files[index].vul_line_match_num = temp_line_match
            # commit，,，
            # ，
            # if temp_nmatch == 0:
            #     file_change_commits = get_commit_history(ros_name, vcs_version, clone_path, compare_path)
            #     print(f"compare_path: {compare_path}\nfile_change_commits: {file_change_commits}")
            nmatch = temp_nmatch
        
        report = reporter.Reporter(patch, source)
        exact_nmatch = report.output(outfile=output_file, use_exact_match_list=True)
        if exact_nmatch == 0:
            print('[!] no exact match found')
            
        not_match_patches:List[ImpactedFile] = []
        for index in range(0, patch_length):
            if index in report._exact_match_vul_list:
                if imp_files[index].exact_vul_match == True:
                    print(f"OneFileTwoExactMatchError: {imp_files[index].patch_info.norm_lines}")
                # 
                imp_files[index].exact_vul_match = True
            else:
                not_match_patches.append(imp_files[index])
                
        not_match_patches_length = len(not_match_patches)
        if not_match_patches_length == 0:
            print("completely detected by redebug")
        else:
            for not_match_patch in not_match_patches:
                print("unmatched patch::")
                print(f"function sig: {not_match_patch.patch_info.function_sig} \nlines:{not_match_patch.patch_info.norm_lines}")
                # ，，
                # 
                # function_sig，Cmake，function_sig 
                if not_match_patch.patch_info.file_ext == 5 or \
                    not_match_patch.patch_info.file_ext == 2:
                    # ，
                    print(f"python-file: {not_match_patch.patch_info.function_sig}\tmatch lines: {not_match_patch.vul_line_match_num}")
                    pass
                else:
                    # ，
                    print(f"nonpython-file: {not_match_patch.patch_info.function_sig}\tmatch lines: {not_match_patch.vul_line_match_num}")
                    pass


                # ，


        # redeubg
        if nmatch > 0 and not_match_patches_length == 0:
            return True, "[]"
        elif nmatch > 0 and exact_nmatch > 0:   # 
            return True, "[]"
        elif nmatch > 0 and exact_nmatch == 0:
            return True, "[]"
        else:
            return False, "[]"



def need_llm(imp_files: List[ImpactedFile]):
    initialized = False
    
    for imp_file in imp_files:
        if initialized == False:
            # 
            if imp_file.exact_patch_match == True and imp_file.exact_vul_match == True:
                continue
            elif imp_file.exact_vul_match == True:
                initialized = True
                has_vul = True
            elif imp_file.exact_patch_match == True:
                initialized = True
                has_vul = False
            else:
                return True, None
        else:
            if imp_file.exact_vul_match == True and has_vul == True:
                continue
            elif imp_file.exact_patch_match == True and has_vul == False:
                continue
            else:
                return True, None
    
    return False, has_vul
            
        
        


def find_candidate_commit_rospackage(base_result_dir, base_version: ROSPackage, head_version: ROSPackage):
    global invoke_count
    if invoke_count > 200:
        return '', '', '', ''
    if "67e1827dbf884bb4a5dbca941444f1096c0950a3" not in base_version.github_url:
        return '', '', '', ''
    
    # if 'ad226136bd1675f886dcbc618044714c2edc8871' not in base_version.github_url or \
    #     base_version.vcs_version != "foxy" or \
    #     head_version.vcs_version != "humble":
    #     return '', '', '', ''
    
    # if 'a569214273acb2015ca0085d6ccf77822083e8a6' not in base_version.github_url or \
    #     base_version.vcs_version != "foxy" or \
    #     head_version.vcs_version != "humble":
    #     return '', '', '', ''
    
    # if base_version.ros_name != 'rclcpp':
    #     return '', '', '', ''
    # issueLLM
    if base_version.vcs_version == 'foxy':
        return '', '', '', ''
    

    print(f"check {base_version.github_url}")

    owner, name, commit_hash = extract_github_info(base_version.github_url)
    diff_file_url = set_commit_api_url(owner, name, commit_hash)
    commit_compare_file_name = commit_hash + '_' + base_version.vcs_version + '_' + head_version.vcs_version
    diff_file_path = os.path.join(base_result_dir, owner, name, 'commit_hash', commit_hash + '.diff')
    diff_dir_path = os.path.dirname(diff_file_path)
    repo_dir_path = os.path.dirname(diff_dir_path)
    clone_path = os.path.join(repo_dir_path, 'target_repo')
    output_file = os.path.join(base_result_dir, 'html', commit_compare_file_name+'.html')
    commit_html_dir = os.path.join(repo_dir_path, 'html')

    if not os.path.exists(diff_dir_path):
        os.makedirs(diff_dir_path)

    if not os.path.exists(commit_html_dir):
        os.makedirs(commit_html_dir)


    repo_url = f"https://github.com/{owner}/{name}"
    # mark by xvv: clone_path，target_repo
    repo_versions = RepoSZZ(repo_full_name='target_repo', repo_url=repo_url, repos_dir=repo_dir_path)
    
    # ，
    switch_to_vcs_version(head_version.ros_name, head_version.vcs_version, clone_path)

    # 
    # if base_version.release_version:
    #     switch_to_release_version(base_version.ros_name, base_version.release_version, clone_path)
    # else:
    switch_to_vcs_version(base_version.ros_name, base_version.vcs_version, clone_path)

    redebug_config.set_ngram_size(1)
    redebug_config.set_magic_cookie()
    imp_files, patch = repo_versions.get_impacted_files(diff_file_path, diff_file_url)
    patch_length = len(imp_files)
    # ：
    source = sourceloader.SourceLoader()
    nmatch = 0
    # ngram_size，hash
    # redebug_config.set_ngram_size(3)
    for index in range(0, patch_length):
        # 
        compare_path = os.path.join(clone_path, imp_files[index].file_path)
        # temp_nmatch 
        temp_nmatch, temp_line_match = source.traverse(source_path=compare_path, patch=patch, specific_patch=index)
        imp_files[index].patch_index = index
        imp_files[index].repo_path = clone_path
        imp_files[index].match_file_repo_path_traces.append(imp_files[index].file_path)
        imp_files[index].match_file_repo_path = imp_files[index].file_path
        imp_files[index].block_match_num = temp_nmatch - nmatch
        imp_files[index].vul_line_match_num = temp_line_match
        # commit，,，
        # ，
        # if temp_nmatch == 0:
        #     file_change_commits = get_commit_history(ros_name, vcs_version, clone_path, compare_path)
        #     print(f"compare_path: {compare_path}\nfile_change_commits: {file_change_commits}")
        nmatch = temp_nmatch
    
    report = reporter.Reporter(patch, source)
    exact_nmatch = report.output(outfile=output_file, use_exact_match_list=True)
    if exact_nmatch == 0:
        print('[!] no exact match found')
    
    # vul snippet
    not_vul_match_patches:List[ImpactedFile] = []
    for index in range(0, patch_length):
        imp_files[index].match_func_repo_name = imp_files[index].patch_info.function_sig
        if index in report._exact_match_vul_list:
            if imp_files[index].exact_vul_match == True:
                print(f"OneFileTwoExactMatchError: {imp_files[index].patch_info.norm_lines}")
            # 
            imp_files[index].exact_vul_match = True
        else:
            not_vul_match_patches.append(imp_files[index])

        if  imp_files[index].has_add_remove == False:
            if imp_files[index] not in not_vul_match_patches:
                not_vul_match_patches.append(imp_files[index])
            
    not_vul_match_patches_length = len(not_vul_match_patches)
    has_add_remove = check_add_remove_line(imp_files)
    
    if not_vul_match_patches_length == 0 and has_add_remove:
        print("completely detected by redebug")
        return True, '[Completely Detected]', True, '[Completely Detected by redebug]'
    else:
        exact_patched_nmatch = report.exact_match_with_patched()
        not_match_patches:List[ImpactedFile] = []
        if exact_patched_nmatch == 0 and has_add_remove:
            not_match_patches = not_vul_match_patches
        else:
            for index in range(0, patch_length):
                if index in report._exact_match_patched_list:
                    if imp_files[index].exact_patch_match == True:
                        print(f"OneFileTwoExactMatchError in Patched match: {imp_files[index].patch_info.patched_norm_lines}")
                    imp_files[index].exact_patch_match = True
                elif imp_files[index].exact_vul_match == True:
                    pass
                else:
                    not_match_patches.append(imp_files[index])
                    
                if imp_files[index].has_add_remove == False and (imp_files[index].exact_vul_match == False or imp_files[index].exact_patch_match == False):
                    if imp_files[index] not in not_match_patches:
                        not_match_patches.append(imp_files[index])

        not_match_patches_length = len(not_match_patches)
        # patch length，
        if not_vul_match_patches_length == patch_length and not_match_patches_length == 0 and has_add_remove:
            return False, '[Already Fixed]', False, '[Already Fixed by redebug]'
        merge_base_commit = get_merge_base_commit(base_version, head_version, clone_path)
        for not_match_patch in not_match_patches:
            print(f"unmatched patch:: {not_match_patch.patch_index}")
            print(f"function sig: {not_match_patch.patch_info.function_sig} \nlines:{not_match_patch.patch_info.norm_lines}")
            # ，，
            # 
            # function_sig，Cmake，function_sig 
            if not_match_patch.patch_info.file_ext == 5 or \
                not_match_patch.patch_info.file_ext == 2:
                # ，
                adequate_file = possible_adequate(not_match_patch, patch)
                # print(f"adequate: {adequate_file}\torigin_file: {not_match_patch.file_path} \tmatch file: {not_match_patch.match_file_repo_path}")
            else:
                # ，@@
                adequate_file = possible_adequate_for_non_compile_file(not_match_patch, patch)
                # print(f"nonpython-file: {not_match_patch.patch_info.function_sig}\tmatch lines: {not_match_patch.vul_line_match_num}")
            
            if adequate_file == False:
                get_commit_history(base_version, head_version, repo_dir_path, not_match_patch, merge_base_commit, patch, commit_hash)
                if not_match_patch.sim_match == False and not_match_patch.exact_vul_match == False and not_match_patch.exact_patch_match == False:
                    should_invoke_llm()
                    generate_prompt_and_invoke_llm_to_identify_block(not_match_patch)
                        
        need_invoke_llm, has_vul = need_llm(imp_files)
        roscan_description = ''
        if need_invoke_llm == False and has_add_remove:
            if has_vul == True:
                roscan_description = '[Completely Detected]'
            if has_vul == False:
                roscan_description = '[Already Fixed]'
        else:
            pr_info = get_related_issue_info(diff_file_url)

            html_output = os.path.join(commit_html_dir, commit_compare_file_name+".html")
            generate_html(pr_info, imp_files, html_output)
            prompt_output = os.path.join(commit_html_dir, commit_compare_file_name+".txt")
            token_count, has_vul = generate_prompt_output(pr_info, imp_files, prompt_output)
            if has_vul != None:
                invoke_count += 1
                roscan_description = '[LLM]'
            print(f"commit hash: {commit_hash}\tbase_version: {base_version.vcs_version}\thead_version: {head_version.vcs_version}\tprompt token count: {token_count}")
            global shortest_token_num
            if token_count < shortest_token_num:
                shortest_token_num = token_count

    print("\n\n")
    print("="*80)
    print("content need to generate prompt")
    # ，

    content = []

    content.append(f"[bug description]\n{pr_info}\n")

    for imp_file in imp_files:
        vul_lines = ''.join(imp_file.patch_info.vul_lines)
        patched_lines = ''.join(imp_file.patch_info.patched_lines)
        
        content.append(f"[Vul lines]\n{vul_lines}\n")
        content.append(f"[Patched lines]\n{patched_lines}\n")
        content.append(f"[Match Result]\n")
        if imp_file.exact_vul_match and imp_file.exact_patch_match:
            if imp_file.has_add_remove:
                print(f"VulPatchMeetError: exact vul match and exact patch match with has_add_remove == true in commit: {commit_hash} base: {base_version.vcs_version} and head: {head_version.vcs_version}")
            if len(imp_file.patch_info.norm_lines) > len(imp_file.patch_info.patched_norm_lines):
                content.append("Other branch is equal to [Vul lines]\n")
            else:
                content.append("Other branch is equal to [Patched lines]\n")
        elif imp_file.has_add_remove == False:
            sim_match = '\n'.join(imp_file.sim_match_line_candidate)
            content.append(f"{sim_match}\n")
        elif imp_file.exact_vul_match:
            content.append("Other branch is equal to [Vul lines]\n")
        elif imp_file.exact_patch_match:
            content.append("Other branch is equal to [Patched lines]\n")
        elif imp_file.sim_match:
            sim_match = '\n'.join(imp_file.sim_match_line_candidate)
            content.append(f"{sim_match}\n")
        else:
            content.append("[No sim lines]\n")

    # redeubg
    if nmatch > 0 and not_vul_match_patches_length == 0:
        return True, "[Completely Detected]", has_vul, roscan_description
    elif nmatch > 0 and not_match_patches_length == 0:
        return False, "[Already Fixed]", has_vul, roscan_description
    elif nmatch > 0 and exact_nmatch > 0:   # 
        return True, "[Partly Detected]", has_vul, roscan_description
    elif nmatch > 0 and exact_nmatch == 0:
        return True, "[Cann't Detected]", has_vul, roscan_description
    else:
        return True, "[Cann't Located]", has_vul, roscan_description



def analyze_manual_commit(row, base_result_dir, max_change_size=50, only_redebug=False):
    
    ros_name = row[0]
    important_git_commit = row[1]
    target_version = row[2]
    dev_status = row[3]
    last_update = row[4]
    vcs_version = row[5]
    ros_url = row[6]
    vcs_type = row[7]
    has_released = row[8]
    release_version = row[9]

    if important_git_commit != "https://github.com/ros2/rclpy/commit/a8450a353215f81a6f3b93499208487fb7ebc489":
        return
    find_candidate_commit(base_result_dir, ros_name, important_git_commit, release_version, vcs_version, only_redebug=only_redebug)


def analyze_api_get(row, base_result_dir, csv_writer, max_change_size=50, only_redebug=False) -> None:
    def check_bug_type_and_info() -> bool:
        if bug_type == "issue related bug":
            if "issue label bug" in bug_information:
                return True
            else:
                return False
        else:
            return False
    
    # 
    ros_name = row[0]  # ROS Name
    commit_id = row[1]  # Commit ID
    commit_url = row[2]  # Commit URL
    message = row[3]  # Message
    comments_count = row[4]  # Comments Count
    comments_url = row[5]  # Comments URL
    bug_type = row[6]  # Bug Type
    bug_information = row[7]  # Bug Information
    base_dev_status = row[8]  # Base Dev Status
    base_last_update = row[9]  # Base Last Update
    base_ros_url = row[10]  # Base ROS URL
    base_vcs_type = row[11]  # Base VCS Type
    base_vcs_version = row[12]  # Base VCS Version
    base_has_released = row[13]  # Base Has Released
    base_release_version = row[14]  # Base Release Version
    head_dev_status = row[15]  # Head Dev Status
    head_last_update = row[16]  # Head Last Update
    head_ros_url = row[17]  # Head ROS URL
    head_vcs_type = row[18]  # Head VCS Type
    head_vcs_version = row[19]  # Head VCS Version
    head_has_released = row[20]  # Head Has Released
    head_release_version = row[21]  # Head Release Version
    manual_result = row[22]
    manual_description = row[23]
    record_redebug_result = row[24]
    record_redebug_description = row[25]
    record_roscan_result = row[26]
    record_roscan_description = row[27]
    manual_check = row[28]
    crd_type = row[29]
    crd_description = row[30]

    important_git_commit = api_url_to_web_url(commit_url)
    if important_git_commit == None:
        return
        raise RuntimeError(f"error invalid url: {commit_url}")
            
    if not check_bug_type_and_info():
        return
    
    # if record_roscan_description == '[LLM]':
    #     raise RuntimeError("just keep it")
    
    # if record_redebug_result != 'TRUE' or manual_check != "FALSE":
    #     raise RuntimeError("just keep it")
        

    base_version = ROSPackage(ros_name, base_dev_status, base_last_update, important_git_commit, base_ros_url, base_vcs_type, base_vcs_version, base_has_released, base_release_version)
    head_version = ROSPackage(ros_name, head_dev_status, head_last_update, important_git_commit, head_ros_url, head_vcs_type, head_vcs_version, head_has_released, head_release_version)
    redebug_result, redebug_description, roscan_result, roscan_description = find_candidate_commit_rospackage(base_result_dir, base_version, head_version)
    # if redebug_result or roscan_result:
    # print(f"has potential bug: {redebug_result}\tredebug result: {redebug_description}\troscan result: {roscan_result}")
    new_row = row[:24] # remove last 4 items
    new_row.extend([redebug_result, redebug_description, roscan_result, roscan_description])
    new_row.extend(row[28:])
    csv_writer.writerow(new_row)

def read_csv_line_by_line(csv_file_path: str, base_result_dir, mode="API_GET", only_redebug=False) -> None:
    """
    CSV，。

    :param csv_file_path: CSV
    :param callback:  
    """
    result_output_dir = os.path.join(base_result_dir, 'html')
    if not os.path.exists(result_output_dir):
        os.makedirs(result_output_dir)

    candidate_csv = os.path.join(base_result_dir, "candidate.csv")
    file_exists = os.path.exists(candidate_csv)
    csvfile = open(candidate_csv,"a+" if file_exists else "w", newline='', encoding='utf-8', errors='replace')
    writer = csv.writer(csvfile)
    # api_header.extend(['Redebug Result', 'Redebug Description','Roscan Result', 'Roscan Description'])
    # if not file_exists:
    #     writer.writerow(api_header)

    with open(csv_file_path, mode='r', encoding='utf-8', errors='replace') as file:
        reader = csv.reader(file)
        header = next(reader)
        if not file_exists:
            writer.writerow(header)
        count = 0
        for row in reader:
            # if count > 1000:
            #     break
            try:
                if mode == "API_GET":
                # callback(row, base_result_dir)
                    analyze_api_get(row, base_result_dir, writer, only_redebug=only_redebug)
                elif mode == "MANUAL":
                    analyze_manual_commit(row, base_result_dir, only_redebug=only_redebug)
                else:
                    raise RuntimeError(f"Unkown mode: {mode}")
            except:
                # ，，
                # write_row = row[:-4] # remove last 4 items
                # write_row.extend([None, None, None, 'should invoke llm'])
                write_row = row
                writer.writerow(write_row)
                print(traceback.format_exc())
            count += 1
    print(f"shortest token num: {shortest_token_num}")
    csvfile.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Find candidate commit.')

    parser.add_argument('-mode', '--mode', type=str, choices=['COMMIT', 'MANUAL', 'REPO_COMMITS'], required=True,
                        help='The mode to run the program in', dest='mode')
    
    parser.add_argument('-commit', '--important_git_commit', type=str,
                        help='The important git commit', dest='important_git_commit')
    parser.add_argument('-vcs', '--vcs_version', type=str,
                        help='The VCS version', dest='vcs_version')

    parser.add_argument('-o', '--base_result_dir', type=str, default='/root/research/roscan/roscan/0823',
                        help='The base result directory', dest='base_result_dir')
    parser.add_argument('-release', '--release_version', type=str, default=None,
                        help='The release version', dest='release_version')
    parser.add_argument('-redebug', '--only_redebug', action='store_true',
                        help='Only redebug', dest='only_redebug')
    # parser.add_argument('-ros_name', '--ros_name', type=str, default=None,
    #                     help='The ROS name', dest='ros_name')
    parser.add_argument('-file_path', '--file_path', type=str,
                        help='The path to the required file', dest='file_path')

    args = parser.parse_args()

    if args.mode == 'COMMIT':
        if not args.important_git_commit or not args.vcs_version:
            parser.error("The COMMIT mode requires --important_git_commit and --vcs_version.")
        
        owner, ros_name, commit_hash = extract_github_info(args.important_git_commit)
        if owner == None:
            owner, ros_name, commit_hash = extract_github_api_commit_info(args.important_git_commit)
            set_commit_web_url(owner, ros_name, commit_hash)


        find_candidate_commit(
            base_result_dir=args.base_result_dir,
            ros_name=ros_name,
            important_git_commit=args.important_git_commit,
            release_version=args.release_version,
            vcs_version=args.vcs_version,
            only_redebug=args.only_redebug
        )
    else:
        if args.base_result_dir is None:
            args.base_result_dir = "/root/research/roscan/roscan/0823"
        if args.mode == 'MANUAL' and args.file_path is None:
            args.file_path = '/root/research/roscan/roscan/dataset/commit_data/manual_check.csv'
        elif args.mode == 'REPO_COMMITS' and args.file_path is None:
            args.file_path = '/root/research/roscan/roscan/dataset/bug_label/candidate.csv'

        if not args.base_result_dir or not args.file_path:
            parser.error("The MANUAL and REPO_COMMITS modes require --base_result_dir and --file_path.")
        
        if args.mode == 'MANUAL':
            read_csv_line_by_line(csv_file_path=args.file_path, base_result_dir=args.base_result_dir, mode="MANUAL", only_redebug=args.only_redebug)
        elif args.mode == 'REPO_COMMITS':
            read_csv_line_by_line(csv_file_path=args.file_path, base_result_dir=args.base_result_dir, only_redebug=args.only_redebug)