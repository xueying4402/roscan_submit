'''
    ，'json2csv.py'
    
    def update_last_update_inconsistency(merged_data)
'''


import csv

def check_inconsistency(row):
    last_update_cols = ['last_update_humble', 'last_update_iron', 'last_update_foxy', 'last_update_rolling']
    last_updates = [row[col] for col in last_update_cols if row[col]]
    last_update_count = len(last_updates)

    if row['last_update_inconsistency'] == '' and last_update_count == 1:
        row['last_update_inconsistency'] = 'none'
    elif row['last_update_inconsistency'] == '' and last_update_count >= 2:
        if len(set(last_updates)) == 1:
            row['last_update_inconsistency'] = 'no'
        else:
            row['last_update_inconsistency'] = 'yes'
    return row


# Read CSV file and update rows in memory

if __name__ == "main":
    updated_rows = []
    with open('/root/research/roscan/roscan/dataset/ros_packages/merged_data_without_version.csv', 'r', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            updated_row = check_inconsistency(row)
            updated_rows.append(updated_row)

    # Write updated rows back to the original file
    with open('/root/research/roscan/roscan/dataset/ros_packages/merged_data_without_version.csv2', 'w', newline='') as csvfile:
        fieldnames = updated_rows[0].keys()
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(updated_rows)

    print("Processing complete.")
