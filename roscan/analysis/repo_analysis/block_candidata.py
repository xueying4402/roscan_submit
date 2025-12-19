# from typing import List
# from analysis.repo_analysis.szz.abstract_szz import ImpactedFile

# def find_code_blocks(imp_files:List[ImpactedFile]):
#     # ，，gpt
#     # 
#     for imp_file in imp_files:
#         if imp_file.sim_match == True:
#             find_code_block(imp_file)
#     pass


# def find_code_block(imp_file:ImpactedFile):
#     if imp_file.vul_line_match_num > imp_file.patch_line_match_num:
#         print(f"vul lines: \n{imp_file.patch_info.vul_lines}")
#     else:
#         print(f"patched lines: \n{imp_file.patch_info.patched_lines}")
#     pass


def find_best_match_blocks(query_list, document, before_empty_lines_count, after_empty_lines_count, function_sig:str=None, need_func_sig_line=False):
    query_set = set(query_list)
    n = len(document)
    best_blocks = []  # 
    max_match_count = 0  # 
    func_sig_line = -1
    if function_sig == None:
        after_function = True
    else:
        after_function = False

    for start in range(n):
        
        if after_function == False:
            if document[start] != function_sig:
                continue
            else:
                func_sig_line = start
                after_function = True
                continue
        
        current_match_count = 0
        match_dict = {line: -1 for line in query_list}  # 
        match_found = set()  # 
        
        for end in range(start, n):
            if document[end] in query_set and document[end] not in match_found:
                match_dict[document[end]] = end  # 
                match_found.add(document[end])
                current_match_count += 1

            # 
            if current_match_count > max_match_count:
                best_blocks = [(start, end, match_dict.copy())]  # 
                max_match_count = current_match_count
            elif current_match_count == max_match_count:
                # 
                if not best_blocks or (end - start + 1) < (best_blocks[0][1] - best_blocks[0][0] + 1):
                    best_blocks = [(start, end, match_dict.copy())]
                elif (end - start + 1) == (best_blocks[0][1] - best_blocks[0][0] + 1):
                    best_blocks.append((start, end, match_dict.copy()))


    # ，
    adjusted_blocks = []
    for start, end, match_dict in best_blocks:
        # 
        for key in query_list:
            if match_dict[key] == -1 and start > 0:
                start -= 1  # 
                while document[start] in query_set or document[start] == '':
                    start -= 1
                    if start <= 0:
                        break
            else:
                break

        # 
        for key in reversed(query_list):
            if match_dict[key] == -1 and end < n - 1:
                end += 1  # 
                while document[end] in query_set or document[end] == '':
                    end += 1
                    if end >= n - 1:
                        break
            else:
                break
        
        new_start = max(start - before_empty_lines_count, 0)
        new_end = min(end + after_empty_lines_count, n - 1)
        
        # 
        adjusted_blocks.append((new_start, new_end, match_dict))
        
    if need_func_sig_line:
        return adjusted_blocks, func_sig_line


    return adjusted_blocks

    return best_blocks