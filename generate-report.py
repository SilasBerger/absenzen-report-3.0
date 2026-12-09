import os
import glob
import shutil
import env_vars
import evento
from pathlib import Path
from openpyxl import load_workbook
from dotenv import load_dotenv
from datetime import datetime
from analysis import analyze
from datetime_util import swiss_date


load_dotenv()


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
    filename_prefix = evento.REPORT_FILENAME_PREFIX
    source_path = Path(os.getenv(env_vars.SOURCE_PATH))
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
    is_dev_mode = os.getenv(env_vars.DEV_MODE_FLAG, 'False').lower() in ['true', '1']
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


def main():
    evento_report_file_path = get_evento_report_file_path_or_fail()
    output_dir = create_output_directory(Path(os.getenv(env_vars.OUTPUT_ROOT_PATH)))
    evento_report_file_path = move_evento_report(evento_report_file_path, output_dir)
    wb = load_workbook(evento_report_file_path, read_only=True)
    ws = wb[evento.REPORT_WORKSHEET_NAME]
    analysis_result = analyze(ws)

    for pers_id in analysis_result:
        student = analysis_result[pers_id]
        stats = student['stats']

        entschuldigte_abwesenheiten = stats['abwesenheiten']['entschuldigt']
        unentschuldigte_abwesenheiten = stats['abwesenheiten']['unentschuldigt']
        unentschuldigte_absenzen = stats['unentschuldigte_absenzen']

        print(f"\n=== {student['first_name']} {student['last_name']} ({len(entschuldigte_abwesenheiten) } entschuldigte + {len(unentschuldigte_abwesenheiten)} unentschuldigte Abwesenheiten / {len(unentschuldigte_absenzen)}L ue) ===")

        print("Entschuldigte Abwesenheiten:")
        for abwesenheit in entschuldigte_abwesenheiten:
            start = abwesenheit[0]
            end = abwesenheit[-1]
            grund = '/'.join(set(l['absence_type'] for l in abwesenheit))
            status = '/'.join(set(l['status'] for l in abwesenheit))
            print(f"- {grund} vom {swiss_date(start['lektion'])} bis {swiss_date(end['lektion'])} ({status})")

        if len(unentschuldigte_absenzen) > 0:
            print('\nUnentschuldigte Absenzen:')
            for absenz in unentschuldigte_absenzen:
                print(f"- {swiss_date(absenz['lektion'])} ({absenz['fach']})")

        abgelaufene = stats['abgelaufene_abwesenheiten']
        if len(abgelaufene) > 0:
            print('\nAbgelaufene Absenzen:')
            for abwesenheit in abgelaufene:
                print(f"- {swiss_date(abwesenheit[-1]['lektion'])} ({abwesenheit[-1]['fach']})")

        verspaetungen = stats['verspaetungen']
        if len(verspaetungen) > 0:
            print('\nVerspätungen:')
            for verspaetung in verspaetungen:
                print(f"- {swiss_date(verspaetung['lektion'])} ({verspaetung['fach']})")

        andere_vorfaelle = stats['andere_vorfaelle']
        if len(andere_vorfaelle) > 0:
            print('\nAndere Vorfälle:')
            for vorfall in andere_vorfaelle:
                print(f"- {swiss_date(vorfall['lektion'])}: {vorfall['absence_type']} ({vorfall['fach']})")


if __name__ == "__main__":
    main()