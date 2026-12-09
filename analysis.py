from evento import EventoCol, PresenceType, AbsenceType
from datetime_util import is_consecutive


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


def _group_consecutive_entries(entries, presence_types = [PresenceType.absenz]):
    res = []
    current_group = []
    relevant_entries = [entry for entry in entries if entry['presence_type'] in presence_types]
    for i in range(len(relevant_entries)):
        entry = relevant_entries[i]
        previous_entry = relevant_entries[i - 1] if i > 0 else None
        if not is_consecutive(previous_entry['lektion'] if previous_entry is not None else None, entry['lektion'], bridge_weekend=True):  # (None, datetime()) is not consecutive
            current_group = []
            res.append(current_group)
        current_group.append(entry)
    return res


def _collect_key_entries(entries):
    verspaetungen = []
    andere_vorfaelle = []
    for entry in entries:
        if entry['presence_type'] == PresenceType.vorfall:
            if entry['absence_type'] == AbsenceType.verspaetung:
                verspaetungen.append(entry)
            else:
                andere_vorfaelle.append(entry)
    return verspaetungen, andere_vorfaelle


def analyze(ws):
    entries_per_student = _extract_entries_per_student(ws)
    for pers_id in entries_per_student:
        student_info = entries_per_student[pers_id]
        entries = student_info['entries']
        student_info['stats']['abwesenheiten'] = _group_consecutive_entries(entries)
        verspaetungen, andere_vorfaelle = _collect_key_entries(entries)
        student_info['stats']['verspaetungen'] = verspaetungen
        student_info['stats']['andere_vorfaelle'] = andere_vorfaelle


    return entries_per_student