from analysis.repo_analysis.szz.abstract_szz import ImpactedFile
from analysis.repo_analysis.block_candidata import find_best_match_blocks
import os

def invoke_llm_to_identify_block(block_prompt_content: str):
    # example:
    # link: https://github.com/ros2/rclpy/commit/263df6d96b79da983e86d637d644fc99e0cd2315
    # file: https://github.com/ros2/rclpy/blob/foxy/rclpy/rclpy/impl/__init__.py
    pass
    

def generate_prompt_and_invoke_llm_to_identify_block(imp_file:ImpactedFile):
    print("imp_file")
    with open(os.path.join(imp_file.repo_path, imp_file.match_file_repo_path), 'r', encoding='utf-8') as file:
        match_file_content = file.read()
        match_file_content_list = match_file_content.split('\n')
        # norm，？
        
        if imp_file.vul_line_match_num >= imp_file.patch_line_match_num:
            candidate_lines = imp_file.patch_info.vul_lines
        else:
            candidate_lines = imp_file.patch_info.patched_lines
            
        if imp_file.func_name_match:
            best_matches, func_sig_line = find_best_match_blocks(candidate_lines, match_file_content_list, function_sig=imp_file.match_func_repo_name, need_func_sig_line=True)
        else:
            best_matches = find_best_match_blocks(candidate_lines, match_file_content_list)
            
        if len(best_matches) == 1:
            best_start, best_end, best_match_mapping = best_matches[0]
        elif len(best_matches) == 0:
            raise RuntimeError(f"IdentifyBlockError: {imp_file.patch_index} lines: {candidate_lines} file_path: {imp_file.match_file_repo_path}")
        else:
            best_start, best_end, best_match_mapping = best_matches[0]
            for best_match in best_matches[1:]:
                temp_best_start, temp_best_end, best_match_mapping = best_match
                if temp_best_start < best_start:
                    best_start = temp_best_start
                if temp_best_end > best_end:
                    best_end = temp_best_end
        
        
        prompt_start_line = best_start - 20
        prompt_end_line = best_end + 20
        if func_sig_line > prompt_start_line:
            prompt_start_line = func_sig_line
        
        imp_file.sim_match = True
        imp_file.sim_match_line_candidate = match_file_content_list[prompt_start_line:prompt_end_line]
        return
        
        match_prompt_content = ''
        for index, line in enumerate(match_file_content_list[prompt_start_line:prompt_end_line]): # prompt_end_line larger than len(match_file_content_list) is ok!
            match_prompt_content += str(index) + '|' + line + '\n'
        
        
        
            
            

    pass