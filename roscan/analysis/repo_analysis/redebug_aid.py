from analysis.repo_analysis.szz.abstract_szz import ImpactedFile
from analysis.redebug import common
from analysis.redebug import patchloader
from analysis.redebug import sourceloader
from analysis.redebug import reporter
from analysis.repo_analysis.invoke_llm import *
import os

def is_function_in_this_file(imp_file: ImpactedFile):
    # ，None
    if not imp_file.match_func_repo_name:
        return None
    
    try:
        source_file = open(os.path.join(imp_file.repo_path, imp_file.match_file_repo_path), 'r')
    except:
        return False
    source_orig_lines = source_file.read()  # file str
    source_file.close()

    function_sig = imp_file.match_func_repo_name

    return function_sig in source_orig_lines

def check_adequate_file(imp_file: ImpactedFile, only_lines=False):
    # 
    if only_lines == False:
        function_in_file = is_function_in_this_file(imp_file)
        if function_in_file:
            imp_file.func_name_match = True
    # norm_line，，，
    adequate_lines = (imp_file.vul_line_match_num // 3) >= (len(imp_file.patch_info.norm_lines) / 2)
    
    adequate_lines = adequate_lines or (imp_file.patch_line_match_num // 3 >= len(imp_file.patch_info.patched_norm_lines) / 2)

    if only_lines == False and function_in_file != None:
        return function_in_file and adequate_lines
    else:
        return adequate_lines


def possible_adequate(imp_file: ImpactedFile, patch: patchloader.PatchLoader, only_lines=False):
    source = sourceloader.SourceLoader() 
    compare_path = os.path.join(imp_file.repo_path, imp_file.match_file_repo_path)
    # 
    temp_nmatch, temp_line_match, patch_line_match = source.traverse(source_path=compare_path, patch=patch, specific_patch=imp_file.patch_index, patch_check=True, possible_adequate_check=True)
    # signature
    imp_file.block_match_num = temp_nmatch
    imp_file.vul_line_match_num = temp_line_match
    imp_file.patch_line_match_num = patch_line_match
    
    # mark by xvv: ，LLM
    if temp_line_match == 0 and patch_line_match == 0:
        return False
    
    if temp_line_match == len(imp_file.patch_info.norm_lines) * 3:
        report = reporter.Reporter(patch, source)
        exact_match = report._exact_match()
        if exact_match > 0:
            imp_file.exact_vul_match = True
            # return True
            
    if patch_line_match == len(imp_file.patch_info.patched_norm_lines) * 3:
        report = reporter.Reporter(patch, source)
        exact_match = report.exact_match_with_patched()
        if exact_match > 0:
            imp_file.exact_patch_match = True
            # return True
        
    if imp_file.has_add_remove and (imp_file.exact_vul_match or imp_file.exact_patch_match):
        return True


    may_adequate = check_adequate_file(imp_file, only_lines)
    if may_adequate:
        imp_file.sim_match = True
        if imp_file.vul_line_match_num > imp_file.patch_line_match_num:
            imp_file.sim_match_line_candidate = source.get_match_lines(source_path=compare_path, specific_patch=imp_file.patch_index, use_match_function_sig=imp_file.func_name_match)
            # print(f"vul lines: \n{imp_file.patch_info.vul_lines}\nsim_match_line_candidate: \n{imp_file.sim_match_line_candidate}")
        else:
            imp_file.sim_match_line_candidate = source.get_match_lines(source_path=compare_path,specific_patch=imp_file.patch_index, use_match_function_sig=imp_file.func_name_match, use_patch=True)
            # print(f"patched lines: \n{imp_file.patch_info.patched_lines}\nsim_match_line_candidate: \n{imp_file.sim_match_line_candidate}")
    
    return may_adequate


def check_adequate_file_for_non_compile_file(imp_file: ImpactedFile):
    # 
    function_in_file = is_function_in_this_file(imp_file)
    if function_in_file == True:
        imp_file.vul_line_match_num += 3
        imp_file.patch_line_match_num += 3

    # norm_line，，，
    adequate_lines = (imp_file.vul_line_match_num // 3) >= (len(imp_file.patch_info.norm_lines) / 2)
    
    adequate_lines = adequate_lines or (imp_file.patch_line_match_num // 3 >= len(imp_file.patch_info.patched_norm_lines) / 2)

    return adequate_lines

# non compile file ，funcion sig 
def possible_adequate_for_non_compile_file(imp_file: ImpactedFile, patch: patchloader.PatchLoader):
    source = sourceloader.SourceLoader()
    compare_path = os.path.join(imp_file.repo_path, imp_file.match_file_repo_path)
    # 
    temp_nmatch, temp_line_match, patch_line_match = source.traverse(source_path=compare_path, patch=patch, specific_patch=imp_file.patch_index, patch_check=True)
    # signature
    imp_file.block_match_num = temp_nmatch
    imp_file.vul_line_match_num = temp_line_match
    imp_file.patch_line_match_num = patch_line_match

    may_adequate = check_adequate_file_for_non_compile_file(imp_file)
    if may_adequate:
        imp_file.sim_match = True
        if imp_file.vul_line_match_num > imp_file.patch_line_match_num:
            imp_file.sim_match_line_candidate = source.get_match_lines(source_path=compare_path, specific_patch=imp_file.patch_index, use_match_function_sig=False)
            # print(f"vul lines: \n{imp_file.patch_info.vul_lines}\nsim_match_line_candidate: \n{imp_file.sim_match_line_candidate}")
        else:
            imp_file.sim_match_line_candidate = source.get_match_lines(source_path=compare_path,specific_patch=imp_file.patch_index, use_match_function_sig=False, use_patch=True)
            # print(f"patched lines: \n{imp_file.patch_info.patched_lines}\nsim_match_line_candidate: \n{imp_file.sim_match_line_candidate}")
    
    return may_adequate
