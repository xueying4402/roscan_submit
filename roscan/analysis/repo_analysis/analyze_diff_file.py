from analysis.repo_analysis.szz.abstract_szz import ImpactedFile
from analysis.repo_analysis.normalize import *
from analysis.repo_analysis.git_commands import *
from analysis.repo_analysis.invoke_llm import *
from typing import List
import bitarray


def rename_func_in_commit(commit_file_diff, imp_file:ImpactedFile, check_old=False):
    if commit_file_diff == None:
        return False
    if imp_file.match_func_repo_name == '':
        return False

    if imp_file.match_func_repo_name and (imp_file.match_func_repo_name not in commit_file_diff):
        return False
    
    assert isinstance(commit_file_diff, str)
    commit_diff_lines = commit_file_diff.splitlines()
    may_old_function_name = ''
    func_name_change_happened = False

    # ，，
    for index, line in enumerate(commit_diff_lines):
        if line.startswith('---'):
            diff_path = line.split()[1]
            if diff_path == '/dev/null':
                # ，
                pass
            may_old_function_file_path = diff_path[2:]

        elif line.startswith('+++ '):
            diff_path = line.split()[1]
            if diff_path == '/dev/null':
                # 
                pass
            may_new_function_file_path = diff_path[2:]

        elif line.startswith('-'):
            may_old_function_name = line[1:].strip()
            may_old_function_name_line_index = index
            if check_old and imp_file.match_func_repo_name in line:
                func_name_change_happened = True
        
        elif line.startswith('+'):
            # 
            if imp_file.match_func_repo_name in line and check_old == False:
                if imp_file.match_file_repo_path != may_new_function_file_path:
                    imp_file.match_file_repo_path_traces.append(may_new_function_file_path)
                    imp_file.match_file_repo_path = may_new_function_file_path
                if may_old_function_name != '' and index - may_old_function_name_line_index < 3:
                    imp_file.match_func_repo_name = may_old_function_name
                    return True
                else:
                    return 'NEWFUNC'
                    raise RuntimeError(f"RenameInFileError: {commit_file_diff}")
            if check_old and func_name_change_happened:
                may_new_function_name = line[1:].strip()
                if imp_file.match_file_repo_path != may_new_function_file_path:
                    imp_file.match_file_repo_path_traces.append(may_new_function_file_path)
                    imp_file.match_file_repo_path = may_new_function_file_path
                if may_old_function_name != '':
                    imp_file.match_func_repo_name = may_new_function_name
                    return True
            
        elif line.startswith('@@'):
            # ，
            may_old_function_name = ''
        else:
            continue

    # ，，
    if may_old_function_file_path != '':
        pass

    return False

def split_file_in_commit(diff_data, new_file_diff_data, imp_file:ImpactedFile):
    if new_file_diff_data == None or diff_data == None:
        return False

    assert isinstance(new_file_diff_data, str)
    assert isinstance(diff_data, str)
    magic_type = common.file_type(os.path.join(imp_file.repo_path, imp_file.match_file_repo_path))  # need absolute path
    if magic_type.startswith('text'):
        main_type, sub_type = magic_type.split('/')
        magic_ext = get_file_type(sub_type)
        # hash
        # new_file_diff_datadiff_data 
        new_file_diff_data_norm_lines = normalize_add_lines_for_commit_file(new_file_diff_data, magic_ext)
        new_file_diff_data_norm_lines_length = len(new_file_diff_data_norm_lines)
        new_file_diff_hash_list = build_hash_list(new_file_diff_data_norm_lines)

        new_commit_diff_hash_list:List[Patch_info_for_diff] = normalize_delete_lines_for_commit(diff_data)

        file_from_candidata = []

        for new_commit_diff_hash in new_commit_diff_hash_list:
            match_count = 0
            if magic_ext != new_commit_diff_hash.file_ext:
                continue

            bit_vector = bitarray.bitarray(2097152)
            for hash in new_commit_diff_hash.hash_list:
                bit_vector[hash] = 1

            for new_file_diff_hash in new_file_diff_hash_list:
                if bit_vector[new_file_diff_hash]:
                    match_count += 1
            
            if match_count // 3 > new_file_diff_data_norm_lines_length / 2:
                file_from_candidata.append(new_commit_diff_hash.file_path)

            bit_vector.clear()

        if len(file_from_candidata) == 1:
            print(f"match file patch trans from{imp_file.match_file_repo_path} to {file_from_candidata[0]}")
            imp_file.match_file_repo_path_traces.append(file_from_candidata[0])
            imp_file.match_file_repo_path = file_from_candidata[0]
            return True
        elif len(file_from_candidata) == 0:
            return 'NEWFILE'
        else:
            should_invoke_llm()
            raise RuntimeError(f"FileCandidateMoreThanOne: match file patch is{imp_file.match_file_repo_path} \
                and file candidatas are{file_from_candidata}")
        
def parse_renamed_paths(diff_output, match_path):
    lines = diff_output.split('\n')
    renamed_paths = []
    
    for line in lines:
        if line.startswith('rename from'):
            old_path = line.split(' ')[2]
        elif line.startswith('rename to'):
            new_path = line.split(' ')[2]

            if new_path == match_path:
                return old_path, new_path

    return None, None  # ， None

def rename_file_in_commit(diff_data, imp_file:ImpactedFile):
    if diff_data == None:
        return False

    if imp_file.match_func_repo_name and imp_file.match_func_repo_name not in diff_data:
        old_path, new_path = parse_renamed_paths(diff_data, imp_file.match_file_repo_path)
        print(f"match file patch trans from{imp_file.match_file_repo_path} to {old_path}")
        imp_file.match_file_repo_path_traces.append(old_path)
        imp_file.match_file_repo_path = old_path
        return True
    
    assert isinstance(diff_data, str)
    should_invoke_llm()
    print(f"should invoke llm: {imp_file.match_file_repo_path}")
    
def parse_renamed_paths_for_old(diff_output, match_path):
    lines = diff_output.split('\n')
    renamed_paths = []
    
    for line in lines:
        if line.startswith('rename from'):
            old_path = line.split(' ')[2]
        elif line.startswith('rename to'):
            new_path = line.split(' ')[2]

            if old_path == match_path:
                return old_path, new_path
    
    return None, None
    
def rename_file_in_commit_for_base(diff_data, imp_file:ImpactedFile):
    if diff_data == None:
        raise RuntimeError(f"RenameDiffFileError: {imp_file}")
    
    old_path, new_path = parse_renamed_paths_for_old(diff_data, imp_file.match_file_repo_path)
    if new_path == None:
        return "DELFILE"
    elif new_path in imp_file.match_file_repo_path_traces:
        return False
    else:
        imp_file.match_file_repo_path_traces.append(new_path)
        imp_file.match_file_repo_path = new_path
        return True
        

if __name__ == '__main__':
    diff_data = get_diff_commit("/root/research/roscan/git_test", "85d163f3f6d313256d666921958d9352b2d4444e")
    old_path, new_path = parse_renamed_paths(diff_data, "python_global_vars_example/change_folder_name/new_class_test2_name_change.py")
    print(f"old_path: {old_path}\nnew_path: {new_path}")
