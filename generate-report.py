import os
from pathlib import Path
from openpyxl import load_workbook
from columns import COL


REPORT_DIR_PATH = Path('reports')
INPUT_WORKSHEET_NAME = 'Daten - Données'



def quit_with_error(msg):
    print(msg)
    exit(1)


def ensure_directory(path):
    path.mkdir(parents=True, exist_ok=True)


def read_unique_input_file_or_fail():
    excel_files = [fname for fname in os.listdir() if fname.endswith('.xlsx')]
    if len(excel_files) > 1:
        quit_with_error('Found multiple .xlsx files at the root of this repository (expected to find only a single presence report).')
    if len(excel_files) < 1:
        quit_with_error('No .xlsx file found at the root of this repository (expected to find a single presence report).')
    filename = excel_files[0]
    wb = load_workbook(filename, read_only=True)
    return (wb, filename)


def find_bottom_row(ws):
    for idx, row  in enumerate(ws.iter_rows()):
        if row[COL.last_name].value is None:
            return idx  # the previous one was the last one but idx is 0-based but row is 1-based, so we don't return idx - 1


def extract_cells(row, col_indices):
    return [row[idx].value for idx in col_indices]


def extract_entries_per_student(ws):
    res = {}
    for row in ws.iter_rows(min_row=2):
        pers_id = row[COL.person_id].value
        if pers_id == None:
            return res
        if pers_id not in res:
            res[pers_id] = {
                'first_name': row[COL.first_name].value,
                'last_name': row[COL.last_name].value,
                'entries': [],
                'stats': {}
            }
        res[pers_id]['entries'].append(extract_cells(row, [
            COL.first_name,
            COL.last_name,
            COL.lesson_from,
            COL.lesson_to,
            COL.presence_type,
            COL.confirmation_status
        ]))


def main():
    ensure_directory(REPORT_DIR_PATH)
    wb, filename = read_unique_input_file_or_fail()
    ws = wb[INPUT_WORKSHEET_NAME]
    entries_per_student = extract_entries_per_student(ws)
    pass


if __name__ == "__main__":
    main()