from analysis.repo_analysis.szz.abstract_szz import ImpactedFile
from typing import List

def check_add_remove_line(imp_files: List['ImpactedFile']):
    add_remove_return = True
    for imp_file in imp_files:
        if imp_file.patch_info.has_remove_line and imp_file.patch_info.has_add_line:
            imp_file.has_add_remove = True
            continue
        else:
            add_remove_return = False
    
    return add_remove_return
    
    