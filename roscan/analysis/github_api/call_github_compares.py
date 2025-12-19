
from concurrent.futures import ProcessPoolExecutor, wait, ALL_COMPLETED, FIRST_COMPLETED, as_completed
import subprocess
import shutil
import traceback
import sys
import csv
import os

def call_github_compares(cmds):
    with ProcessPoolExecutor(max_workers=1) as executor:
        all_task = (executor.submit(call_github_compare,row) for row in cmds)
        
        for task in as_completed(all_task):
            # 
            pass
            # try:
            #     data = task.result()
            #     if len(data) == 4 and data[0] == False:
            #         if 'Etherscan API rate limit exceeded' in str(data[2]):
            #             new_feature = executor.submit(call_github_compare, data[3])
            #             data = new_feature.result()
                    
            #         if len(data) == 4 and data[0] == False:
            #             if data[1].endswith(".sol"):
            #                 graph_dir_name = os.path.basename(data[1]).split(".sol")[0]
            #                 error_completed.append(graph_dir_name)
            #             else:
            #                 error_completed.append(data[1])
            # except Exception as e:
            #     data = e
            # finally:
            #     if data:
            #         print("contractlint completed: ", f"{data}")

# def call_github_compare(cmd):
#     try:
#         with subprocess.Popen(
#             cmd,
#             stdout=subprocess.PIPE,
#             stderr=subprocess.PIPE,
#             executable=shutil.which(cmd[0]),
#         ) as process:
#             stdout_bytes, stderr_bytes = process.communicate()
#             stdout, stderr = (
#                 stdout_bytes.decode(errors="backslashreplace"),
#                 stderr_bytes.decode(errors="backslashreplace"),
#             )  # convert bytestrings to unicode strings
#             if stderr:
#                 formatted_error = f"{stderr}"
#                 raise RuntimeError(formatted_error)
#             return " ".join(cmd)
#     except OSError as error:
#         raise RuntimeError(error)
#     except Exception as e:
#         return False, cmd[3], e, cmd
    
def call_github_compare():
    pass