from analysis.repo_analysis.szz.abstract_szz import ImpactedFile
from analysis.repo_analysis.invoke_llm import invoke_llm
from analysis.repo_analysis.llm_result_analyze import analyze_string
from typing import List

def generate_prompt_output(pr_info: str, imp_files: List['ImpactedFile'], output_file: str):
    # 
    content = []

    #  bug 
    content.append(f"[bug description]\n{pr_info}\n")

    #  impacted files 
    for imp_file in imp_files:
        #  f-string，
        vul_lines = ''.join(imp_file.patch_info.vul_lines)
        patched_lines = ''.join(imp_file.patch_info.patched_lines)
        
        content.append(f"[Vul lines]\n{vul_lines}\n")
        content.append(f"[Patched lines]\n{patched_lines}\n")
        content.append(f"[Match Result]\n")
        if imp_file.exact_vul_match and imp_file.exact_patch_match:
            if imp_file.has_add_remove:
                print(f"VulPatchMeetError: exact vul match and exact patch match with has_add_remove == true")
            if len(imp_file.patch_info.norm_lines) > len(imp_file.patch_info.patched_norm_lines):
                content.append(f"{vul_lines}")
                # content.append("Other branch is equal to [Vul lines]\n")
            else:
                content.append(f"{patched_lines}")
                # content.append("Other branch is equal to [Patched lines]\n")
        elif imp_file.has_add_remove == False:
            sim_match = '\n'.join(imp_file.sim_match_line_candidate)
            content.append(f"{sim_match}\n")
        elif imp_file.exact_vul_match:
            # content.append("Other branch is equal to [Vul lines]\n")
            content.append(f"{vul_lines}")
        elif imp_file.exact_patch_match:
            # content.append("Other branch is equal to [Patched lines]\n")
            content.append(f"{patched_lines}")
        elif imp_file.sim_match:
            sim_match = '\n'.join(imp_file.sim_match_line_candidate)
            content.append(f"{sim_match}\n")
        else:
            content.append("[No sim lines]\n")
            
    final_content = ''.join(content)
    with open(output_file, 'w') as file:
        written_chars = file.write(final_content)
        file.write("\n\n" +  "="*80 + "\n")
        file.write("llm result: \n")
    return 0, None
            

    # 
    final_content = ''.join(content)
    llm_result = ''
    llm_bool = None
    if len(final_content) <= 100000:
        print(f"generate bug info and invoke llm: {output_file}")
        llm_result = invoke_llm(final_content)
        llm_bool = analyze_string(llm_result)
        if llm_bool == None:
            llm_bool == llm_result[:4096]
        

    # ，
    with open(output_file, 'w') as file:
        written_chars = file.write(final_content)
        file.write("\n\n" +  "="*80 + "\n")
        file.write("llm result: \n")
        file.write(llm_result)

    return written_chars, llm_bool
