import os
import glob
import shutil
from pathlib import Path
from openpyxl import load_workbook
from columns import COL
from dotenv import load_dotenv
from datetime import datetime


load_dotenv()


SOURCE_PATH = 'SOURCE_PATH'
EVENTO_REPORT_FILENAME_PREFIX = 'EVENTO_REPORT_FILENAME_PREFIX'
EVENTO_REPORT_WORKSHEET_NAME = 'EVENTO_REPORT_WORKSHEET_NAME'
OUTPUT_ROOT_PATH = 'OUTPUT_ROOT_PATH'
DEV_MODE_FLAG = 'DEV'


def quit_with_error(msg):
    print(msg)
    exit(1)


def log_success(msg):
    print(f"✅ {msg}")


def log_dev(msg):
    print(f"🛠️ {msg}")


def ensure_directory(path):
    path.mkdir(parents=True, exist_ok=True)


def get_evento_report_file_path_or_fail():
    filename_prefix = os.getenv(EVENTO_REPORT_FILENAME_PREFIX)
    source_path = Path(os.getenv(SOURCE_PATH))
    glob_pattern = str(source_path / f'{filename_prefix}*.xlsx')
    candidates = [[c_path, os.path.getctime(c_path)] for c_path in glob.glob(glob_pattern)]
    if len(candidates) == 0:
        quit_with_error(f"No Evento report files found matching glob pattern '{glob_pattern}'.")
    return Path(sorted(candidates, key=lambda x: x[1], reverse=True)[0][0])


def create_output_directory(output_root_path):
    output_dirname = f'Report_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}'
    output_dir_path = output_root_path / output_dirname
    ensure_directory(output_dir_path)
    log_success(f"Created report output directory '{output_dir_path}'.")
    return output_dir_path


def move_evento_report(evt_report_path, output_dir):
    is_dev_mode = os.getenv(DEV_MODE_FLAG, 'False').lower() in ['true', '1']
    tmp_copy_file_path = evt_report_path.parent / '_absenzen_report_generator_tmp.xlsx'
    if is_dev_mode:
        shutil.copy2(evt_report_path, tmp_copy_file_path)
    new_evt_report_path = output_dir / evt_report_path.name
    shutil.move(evt_report_path, new_evt_report_path)
    log_success(f"Moved Evento report '{evt_report_path.name}' to output directory.")
    if is_dev_mode:
        shutil.move(tmp_copy_file_path, evt_report_path)
        log_dev(f"Kept a copy of Evento report '{evt_report_path.name}' in the source directory.")
    return new_evt_report_path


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
        lesson, presence_type, status = extract_cells(row, [
            COL.lesson_from,
            COL.presence_type,
            COL.confirmation_status
        ])
        res[pers_id]['entries'].append({lesson, presence_type, status})


def main():
    evento_report_file_path = get_evento_report_file_path_or_fail()
    output_dir = create_output_directory(Path(os.getenv(OUTPUT_ROOT_PATH)))
    evento_report_file_path = move_evento_report(evento_report_file_path, output_dir)
    wb = load_workbook(evento_report_file_path, read_only=True)
    ws = wb[os.getenv(EVENTO_REPORT_WORKSHEET_NAME)]
    entries_per_student = extract_entries_per_student(ws)
    print(entries_per_student)


if __name__ == "__main__":
    main()