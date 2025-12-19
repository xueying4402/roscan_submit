import json
import csv
from collections import defaultdict
import os

# 

import csv
import json
import argparse
from collections import defaultdict


def process_json_files(file_versions):
    #  JSON 
    merged_data = defaultdict(lambda: {'last_update': defaultdict(str), 'dev_status': defaultdict(str),
                                       'github_url': 'undefined', 'vcs_version': defaultdict(str),
                                       'ros_url': defaultdict(str), 'vcs_type': defaultdict(str),
                                       'has_released': defaultdict(str), 'release_version': defaultdict(str)})
    invalid_entries = []

    #  JSON 
    for file, version in file_versions.items():
        with open(file, 'r') as f:
            data = json.load(f)
            # 
            for entry in data:
                ros_name = entry['ros_name']
                #  merged_data 
                merged_data[ros_name]['last_update'][version] = entry['last_update']
                merged_data[ros_name]['dev_status'][version] = entry['dev_status']
                merged_data[ros_name]['vcs_version'][version] = entry['vcs_version']
                merged_data[ros_name]['ros_url'][version] = entry['ros_url']
                merged_data[ros_name]['vcs_type'][version] = entry['vcs_type']
                merged_data[ros_name]['has_released'][version] = entry['has_released']
                merged_data[ros_name]['release_version'][version] = entry['release_version']
                #  github_url  'undefined'  github_url ， 'undefined'，
                if merged_data[ros_name]['github_url'] != 'undefined' and \
                        merged_data[ros_name]['github_url'] != entry['github_rul']:
                    merged_data[ros_name]['github_url'] = 'undefined'
                else:
                    merged_data[ros_name]['github_url'] = entry['github_rul']
                #  vcs_type  has_released ， invalid_entries 
                if entry['vcs_type'] != 'git' or (entry['has_released'] != 'RELEASED' and \
                                                  entry['has_released'] != 'MAINTAINED'):
                    invalid_entries.append(entry)

    return merged_data, invalid_entries


def update_last_update_inconsistency(merged_data):
    #  last_update_inconsistency 
    for ros_name, values in merged_data.items():
        #  last_update 
        last_update_values = [values['last_update'][version] for version in ['humble', 'iron', 'foxy', 'rolling']]
        # 
        non_empty_count = sum(1 for value in last_update_values if value)
        # ， last_update_inconsistency  'none'
        if non_empty_count == 1:
            values['last_update_inconsistency'] = 'none'
        # 
        elif non_empty_count >= 2:
            # 
            if all(value == last_update_values[0] for value in last_update_values):
                values['last_update_inconsistency'] = 'no'
            else:
                values['last_update_inconsistency'] = 'yes'
        # ， 'none'
        else:
            values['last_update_inconsistency'] = 'none'

    return merged_data


def write_to_csv(merged_data, invalid_entries, output_file):
    #  CSV 
    with open(output_file, 'w', newline='') as csvfile:
        fieldnames = ['ros_name',
                      'dev_status_humble', 'last_update_humble', 'vcs_version_humble', 'ros_url_humble',
                      'vcs_type_humble', 'has_released_humble', 'release_version_humble',
                      'dev_status_iron', 'last_update_iron', 'vcs_version_iron', 'ros_url_iron',
                      'vcs_type_iron', 'has_released_iron', 'release_version_iron',
                      'dev_status_foxy', 'last_update_foxy', 'vcs_version_foxy', 'ros_url_foxy',
                      'vcs_type_foxy', 'has_released_foxy', 'release_version_foxy',
                      'dev_status_rolling', 'last_update_rolling', 'vcs_version_rolling', 'ros_url_rolling',
                      'vcs_type_rolling', 'has_released_rolling', 'release_version_rolling',
                      'github_url', 'last_update_inconsistency']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        #  CSV 
        for ros_name, values in merged_data.items():
            writer.writerow({'ros_name': ros_name,
                             'dev_status_humble': values['dev_status'].get('humble', ''),
                             'last_update_humble': values['last_update'].get('humble', ''),
                             'vcs_version_humble': values['vcs_version'].get('humble', ''),
                             'ros_url_humble': values['ros_url'].get('humble', ''),
                             'vcs_type_humble': values['vcs_type'].get('humble', ''),
                             'has_released_humble': values['has_released'].get('humble', ''),
                             'release_version_humble': values['release_version'].get('humble', ''),
                             'dev_status_iron': values['dev_status'].get('iron', ''),
                             'last_update_iron': values['last_update'].get('iron', ''),
                             'vcs_version_iron': values['vcs_version'].get('iron', ''),
                             'ros_url_iron': values['ros_url'].get('iron', ''),
                             'vcs_type_iron': values['vcs_type'].get('iron', ''),
                             'has_released_iron': values['has_released'].get('iron', ''),
                             'release_version_iron': values['release_version'].get('iron', ''),
                             'dev_status_foxy': values['dev_status'].get('foxy', ''),
                             'last_update_foxy': values['last_update'].get('foxy', ''),
                             'vcs_version_foxy': values['vcs_version'].get('foxy', ''),
                             'ros_url_foxy': values['ros_url'].get('foxy', ''),
                             'vcs_type_foxy': values['vcs_type'].get('foxy', ''),
                             'has_released_foxy': values['has_released'].get('foxy', ''),
                             'release_version_foxy': values['release_version'].get('foxy', ''),
                             'dev_status_rolling': values['dev_status'].get('rolling', ''),
                             'last_update_rolling': values['last_update'].get('rolling', ''),
                             'vcs_version_rolling': values['vcs_version'].get('rolling', ''),
                             'ros_url_rolling': values['ros_url'].get('rolling', ''),
                             'vcs_type_rolling': values['vcs_type'].get('rolling', ''),
                             'has_released_rolling': values['has_released'].get('rolling', ''),
                             'release_version_rolling': values['release_version'].get('rolling', ''),
                             'github_url': values['github_url'],
                             'last_update_inconsistency': values.get('last_update_inconsistency', '')
                             })


def main():
    default_output_file = "/root/research/roscan/roscan/dataset/ros_packages/merged_data.csv"
    default_file_versions = {
        '/root/research/roscan/roscan/dataset/ros_packages/humble.json': 'humble',
        '/root/research/roscan/roscan/dataset/ros_packages/iron.json': 'iron',
        '/root/research/roscan/roscan/dataset/ros_packages/foxy.json': 'foxy',
        '/root/research/roscan/roscan/dataset/ros_packages/rolling.json': 'rolling'
    }

    parser = argparse.ArgumentParser(description="Process JSON files and generate CSV output.")
    parser.add_argument("output_file", help="Output CSV file name", default=default_output_file, nargs='?')
    parser.add_argument("--file_versions", nargs='?', default=default_file_versions.items(), metavar="FILE:VERSION", help="JSON file versions")

    args = parser.parse_args()

    output_file = args.output_file
    file_versions = dict(args.file_versions) if args.file_versions else default_file_versions

    merged_data, invalid_entries = process_json_files(file_versions)
    merged_data = update_last_update_inconsistency(merged_data)
    write_to_csv(merged_data, invalid_entries, output_file)


if __name__ == "__main__":
    main()
