import os
import env_vars
from datetime import datetime
from evento import EventoCol, PresenceType, AbsenceType, ConfirmationStatus
from datetime_util import is_consecutive, days_between


def _extract_cells(row, col_indices):
    return [row[idx].value for idx in col_indices]


def _extract_entries_per_student(ws):
    res = {}
    for row in ws.iter_rows(min_row=2):
        pers_id = row[EventoCol.person_id].value
        if pers_id == None:
            return res
        if pers_id not in res:
            res[pers_id] = {
                'first_name': row[EventoCol.first_name].value,
                'last_name': row[EventoCol.last_name].value,
                'entries': [],
                'stats': {}
            }
        lesson, presence_type, absence_type, fach, status = _extract_cells(row, [
            EventoCol.lesson_from,
            EventoCol.presence_type,
            EventoCol.absence_type,
            EventoCol.subject,
            EventoCol.confirmation_status
        ])
        res[pers_id]['entries'].append({'lektion': lesson, 'presence_type': presence_type, 'absence_type': absence_type, 'fach': fach, 'status': status})


def _group_consecutive_entries(entries, filter):
    res = []
    current_group = []
    relevant_entries = [entry for entry in entries if filter(entry)]
    for i in range(len(relevant_entries)):
        entry = relevant_entries[i]
        previous_entry = relevant_entries[i - 1] if i > 0 else None
        if not is_consecutive(previous_entry['lektion'] if previous_entry is not None else None, entry['lektion'], bridge_weekend=True):  # (None, datetime()) is not consecutive
            current_group = []
            res.append(current_group)
        current_group.append(entry)
    return res


def _collect_overdue_abwesenheiten(abwesenheiten):
    allowed_period = int(os.getenv(env_vars.EXCUSE_PERIOD_DAYS))
    overdue = []
    for abwesenheit in abwesenheiten:
        end_date = abwesenheit[-1]['lektion']
        has_open_status = len([absenz for absenz in abwesenheit if absenz['status'] == ConfirmationStatus.zu_bestaetigen]) > 0
        days_since_end_date = days_between(end_date, datetime.now())
        if has_open_status and days_since_end_date > allowed_period:
            overdue.append(abwesenheit)
    return overdue


def _collect_other_noteworthy_entries(entries):
    verspaetungen = []
    andere_vorfaelle = []
    unentschuldigte_absenzen = []
    for entry in entries:
        if entry['presence_type'] == PresenceType.vorfall:
            if entry['absence_type'] == AbsenceType.verspaetung:
                verspaetungen.append(entry)
            else:
                andere_vorfaelle.append(entry)
        if entry['presence_type'] == PresenceType.absenz and entry['status'] == ConfirmationStatus.unentschuldigt:
            unentschuldigte_absenzen.append(entry)
    return verspaetungen, andere_vorfaelle, unentschuldigte_absenzen


def analyze(ws):
    entries_per_student = _extract_entries_per_student(ws)
    for pers_id in entries_per_student:
        student_info = entries_per_student[pers_id]
        entries = student_info['entries']
        stats = student_info['stats']

        abwesenheiten = _group_consecutive_entries(entries, lambda entry: entry['presence_type'] == PresenceType.absenz)
        entschuldigte_abwesenheiten = [abwesenheit for abwesenheit in abwesenheiten if len([absenz for absenz in abwesenheit if absenz['status'] == ConfirmationStatus.unentschuldigt]) == 0]
        unentschuldigte_abwesenheiten = [abwesenheit for abwesenheit in abwesenheiten if len([absenz for absenz in abwesenheit if absenz['status'] == ConfirmationStatus.unentschuldigt]) > 0]
        stats['abwesenheiten'] = {
            'entschuldigt': entschuldigte_abwesenheiten,
            'unentschuldigt': unentschuldigte_abwesenheiten
        }
        stats['abgelaufene_abwesenheiten'] = _collect_overdue_abwesenheiten(abwesenheiten)

        verspaetungen, andere_vorfaelle, unentschuldigte = _collect_other_noteworthy_entries(entries)
        stats['verspaetungen'] = verspaetungen
        stats['andere_vorfaelle'] = andere_vorfaelle
        stats['unentschuldigte_absenzen'] = unentschuldigte


    return entries_per_student