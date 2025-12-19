import os
import pandas as pd
from deprecated import deprecated

# 
# ，
@deprecated(reason='use file "data_loader.py" instead', version='0.0.1')
def update_csv_file(directory, csv_file_name=None, xlsx_file_name="manual_check.xlsx"):
    if csv_file_name == None:
        base_name = os.path.splitext(xlsx_file_name)[0]
        # csv
        csv_file_name = base_name + '.csv'
    csv_file_path = os.path.join(directory, csv_file_name)
    xlsx_file_path = os.path.join(directory, xlsx_file_name)

    if os.path.exists(xlsx_file_path):
        if not os.path.exists(csv_file_path):
            # XLSXCSV
            data = pd.read_excel(xlsx_file_path)
            data.to_csv(csv_file_path, index=False)
            print("XLSXCSV。")
        else:
            csv_modification_date = os.path.getmtime(csv_file_path)
            xlsx_modification_date = os.path.getmtime(xlsx_file_path)

            if csv_modification_date < xlsx_modification_date:
                # XLSXCSV
                data = pd.read_excel(xlsx_file_path)
                data.to_csv(csv_file_path, index=False)
                print("XLSXCSV。")
            else:
                print("CSVXLSX，。")
    else:
        print("XLSX.")