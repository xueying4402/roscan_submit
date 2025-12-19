import pandas as pd
import os
import csv
from collections import defaultdict
from typing import Callable, Dict, List, Any
import traceback

def convert_xlsx_to_csv_in_same_directory(xlsx_file_path: str) -> str:
    """
    ExcelCSV。

    :param xlsx_file_path: Excel
    :return: CSV
    """
    # Excel
    df = pd.read_excel(xlsx_file_path)
    
    # （）
    directory, filename = os.path.split(xlsx_file_path)
    filename_without_ext = os.path.splitext(filename)[0]
    
    # CSV
    csv_file_path = os.path.join(directory, f"{filename_without_ext}.csv")
    
    # CSV
    df.to_csv(csv_file_path, index=False)
    
    return csv_file_path

def extract_columns_from_csv(csv_file_path: str) -> Dict[str, List[List[Any]]]:
    """
    CSVimportant_git_commit、target_version()、ros_name，
    ，ros_name，important_git_committarget_version。

    :param csv_file_path: CSV
    :return: ，ros_name，important_git_committarget_version
    """
    # CSV
    df = pd.read_csv(csv_file_path)

    # ，
    result_dict = defaultdict(list)

    # ，
    for _, row in df.iterrows():
        ros_name = row['ros_name']
        important_git_commit = row['important_git_commit']
        target_version = row['target_version()']
        result_dict[ros_name].append([important_git_commit, target_version])

    # NaN
    result_dict = {k: v for k, v in result_dict.items() if not any(pd.isna(i) for sublist in v for i in sublist)}

    return result_dict

def save_dict_to_csv(dictionary: Dict[str, List[List[Any]]], csv_file_path: str) -> None:
    """
    CSV。

    :param dictionary: 
    :param csv_file_path: CSV
    """
    with open(csv_file_path, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['ros_name', 'important_git_commit', 'target_version()'])
        for ros_name, values in dictionary.items():
            for value in values:
                writer.writerow([ros_name] + value)

def read_csv_line_by_line(csv_file_path: str, base_result_dir, callback: Callable[[List[str]], None]) -> None:
    """
    CSV，。

    :param csv_file_path: CSV
    :param callback:  
    """
    result_output_dir = os.path.join(base_result_dir, 'html')
    if not os.path.exists(result_output_dir):
        os.makedirs(result_output_dir)
    with open(csv_file_path, mode='r', encoding='utf-8', errors='replace') as file:
        reader = csv.reader(file)
        next(reader)
        count = 0
        for row in reader:
            if count > 55:
                break
            try:
                callback(row, base_result_dir)
            except:
                print(traceback.format_exc())
            count += 1

if __name__ == "__main__":
    # 
    # xlsx_file_path = '/root/research/roscan/learn/redebug/scripts/ros_bugs.xlsx'  # Excel
    # csv_file_path = convert_xlsx_to_csv_in_same_directory(xlsx_file_path)
    # print(f" {csv_file_path}")

    # # 
    # result_dict = extract_columns_from_csv(csv_file_path)

    # # CSV
    processed_csv_file_path = '/root/research/roscan/learn/redebug/scripts/redebug_read2.csv'
    # save_dict_to_csv(result_dict, processed_csv_file_path)
    # print(f" {processed_csv_file_path}")

    # base_result_dir = '/root/research/roscan/learn/redebug/0526'

    # CSV
    # read_csv_line_by_line(processed_csv_file_path, call_redebug)