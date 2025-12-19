from urllib.request import urlopen
from urllib.request import Request
import datetime
import json
from time import sleep
import sys
import csv
sys.path.append("/root/research/roscan/roscan/roscan")
from lib.send_request import *
from lib.logger import *
from lib.timeout_decorator import timeout
from analysis.github_api.issue import Issue
from analysis.github_api.issue_tracker import IssueTracker
from analysis.github_api.ros_repo import ROSPackage
from analysis.github_api.compare_tracker import CompareAnalyzer
from analysis.github_api.bug_check import *
from lib.extract_github_url import *
from typing import List
import re
import traceback
import os
    
@timeout(7200)
def compare_ros_version_tracker(ros_versions: List[ROSPackage], log):
    ros_versions_length = len(ros_versions)
    # version，，issue
    RequestSender.set_logger(log)
    owner, name = extract_owner_and_name_from_github_url(ros_versions[0].github_url)
    filename = "/root/research/roscan/roscan/roscan/analysis/github_api/0513/{owner}/{name}/result.csv".format(owner=owner, name=name)
    issues = IssueTracker(owner, name, log)
    issues.print_bug_related_issues()
    for i in range(ros_versions_length):
        for j in range(i+1, ros_versions_length):
            # if ros_versions[i].vcs_version not in ["foxy", "humble"] or ros_versions[j].vcs_version not in ["foxy", "humble"]:
            #     continue
            log.info(f"exec {ros_versions[i].github_url} {ros_versions[i].release_version} {ros_versions[i].vcs_version}\n {ros_versions[j].release_version} {ros_versions[j].vcs_version}")
            compare_ij = CompareAnalyzer(owner, name, ros_versions[i], ros_versions[j], issues, log)
            compare_ij.print_into_csv(filename)
            compare_ji = CompareAnalyzer(owner, name, ros_versions[j], ros_versions[i], issues, log)
            compare_ji.print_into_csv(filename)


def uniqe_compare_versions(ros_versions: List[ROSPackage]):
    unique_versions:List[ROSPackage] = []
    
    for candidata_version in ros_versions:
        is_unique = True
        if candidata_version == None:
            continue
        for version in unique_versions:
            if candidata_version.release_version and version.release_version and \
                candidata_version.release_version == version.release_version:
                is_unique = False
            if (not candidata_version.release_version) and (not version.release_version) and \
                candidata_version.vcs_version == version.vcs_version:
                is_unique = False
        if is_unique:
            unique_versions.append(candidata_version)
    
    return unique_versions

def main(filepath):
    with open(filepath, 'r') as file:
        reader = csv.reader(file)
        next(reader)  # 
        count = 0
        for row in reader:
            name = row[0]
            # if get_test_mode() and name != "launch_ros":
            #     continue

            if name != "rclcpp":
                continue

            dev_status_humble = row[1]
            last_update_humble = row[2]
            vcs_version_humble = row[3]
            ros_url_humble = row[4]
            vcs_type_humble = row[5]
            has_released_humble = row[6]
            release_version_humble = row[7]

            dev_status_iron = row[8]
            last_update_iron = row[9]
            vcs_version_iron = row[10]
            ros_url_iron = row[11]
            vcs_type_iron = row[12]
            has_released_iron = row[13]
            release_version_iron = row[14]

            dev_status_foxy = row[15]
            last_update_foxy = row[16]
            vcs_version_foxy = row[17]
            ros_url_foxy = row[18]
            vcs_type_foxy = row[19]
            has_released_foxy = row[20]
            release_version_foxy = row[21]

            dev_status_rolling = row[22]
            last_update_rolling = row[23]
            vcs_version_rolling = row[24]
            ros_url_rolling = row[25]
            vcs_type_rolling = row[26]
            has_released_rolling = row[27]
            release_version_rolling = row[28]

            github_url = row[29]
            
            
            humble, iron, foxy, rolling = None, None, None, None

            # last_update，
            if last_update_humble:
                humble = ROSPackage(name, dev_status_humble, last_update_humble, github_url, ros_url_humble, vcs_type_humble, vcs_version_humble, has_released_humble, release_version_humble)
            if last_update_iron:
                iron = ROSPackage(name, dev_status_iron, last_update_iron, github_url, ros_url_iron, vcs_type_iron, vcs_version_iron, has_released_iron, release_version_iron)
            if last_update_foxy:
                foxy = ROSPackage(name, dev_status_foxy, last_update_foxy, github_url, ros_url_foxy, vcs_type_foxy, vcs_version_foxy, has_released_foxy, release_version_foxy)
            if last_update_rolling:
                rolling = ROSPackage(name, dev_status_rolling, last_update_rolling, github_url, ros_url_rolling, vcs_type_rolling, vcs_version_rolling, has_released_rolling, release_version_rolling)
            
            
            
            compare_ros_versions = uniqe_compare_versions([humble, iron, foxy, rolling])

            # count += 1
            # if count < 367:
            #     continue

            if len(compare_ros_versions) > 1:
                github_url_owner, github_url_name = extract_owner_and_name_from_github_url(github_url)
                log_path = "/root/research/roscan/roscan/roscan/analysis/github_api/0513/{owner}/{name}/1.log".format(owner=github_url_owner, name=github_url_name)
                work_dir = os.path.dirname(log_path)
                os.makedirs(work_dir, exist_ok=True)
                # log，
                log_name = 'analyze.{owner}.{name}'.format(owner=github_url_owner, name=github_url_name)
                log = init_logging(log_name, log_path, file_mode='w', console=False, level=logging.DEBUG)
                try:
                    if not get_test_mode():
                        RequestSender.check_remaining_token()
                    compare_ros_version_tracker(compare_ros_versions, log)
                    if not get_test_mode():
                        sleep(1800)
                    pass
                except Exception as e:
                    log.error("Repo check Error: %s", str(e), exc_info=True)



if __name__ == "__main__":
    # use_test_mode()
    main("/root/research/roscan/roscan/dataset/ros_packages/merged_data.csv")