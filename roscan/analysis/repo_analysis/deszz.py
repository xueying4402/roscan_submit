import os
import logging as log
import traceback
from typing import List, Set, Tuple
import subprocess
import json

from git import Commit




from pydriller import ModificationType, GitRepository as PyDrillerGitRepo
import Levenshtein

from analysis.redebug import patchloader
from analysis.redebug.common import PatchInfo
from analysis.repo_analysis.szz.abstract_szz import AbstractSZZ, ImpactedFile
from lib.send_request import *


class RepoSZZ(AbstractSZZ):
    '''
    SZZ，
    commit
    '''
    def __init__(self, repo_full_name: str, repo_url: str, repos_dir: str = None, use_temp_dir: bool = False):
        super().__init__(repo_full_name, repo_url, repos_dir, use_temp_dir)
        
    def find_bic(self, fix_commit_hash: str, impacted_files: List[ImpactedFile], **kwargs) -> Set[Commit]:
        return super().find_bic(fix_commit_hash, impacted_files, **kwargs)
    
    def get_impacted_files(self, diff_file_path, diff_file_url, file_ext_to_parse: List[str] = None) -> Tuple[List[ImpactedFile], patchloader.PatchLoader]:
        diff_dir_path = os.path.dirname(diff_file_path)
        if not os.path.exists(diff_dir_path):
            os.makedirs(diff_dir_path)
        result = RequestSender.send_diff_request(diff_file_url)
        with open(diff_file_path, mode='w', encoding='utf-8') as file:
            file.write(result)
        
        patch = patchloader.PatchLoader()
        npatch = patch.traverse(patch_path=diff_file_path)
        if npatch == 0:
            print('[!] no patch to be queried')
            
        impacted_files:List[ImpactedFile] = []
        for patchinfo in patch._patch_list:
            file_path = patchinfo.file_path.split(" ")[1]
            impacted_files.append(ImpactedFile(file_path, patchinfo))
        
        return impacted_files, patch
            
        
        
        
        