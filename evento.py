def _to_col_num(col_str):
    sum = 0
    for pos, letter in enumerate(reversed(col_str)):
        sum += (ord(letter) - 64) * 26**pos
    return sum - 1  # A = 0


class EventoCol:
    person_id = _to_col_num('K')
    last_name = _to_col_num('L')
    first_name = _to_col_num('M')
    subject = _to_col_num('X')
    lesson_from = _to_col_num('BA')
    lesson_to = _to_col_num('BB')
    presence_type = _to_col_num('BD')
    absence_type = _to_col_num('BF')
    confirmation_status = _to_col_num('BI')
    date_registered = _to_col_num('BJ')
    semester_from_to = _to_col_num('BK')
    half_day = _to_col_num('BO')
    weekday = _to_col_num('BP')
    calendar_week = _to_col_num('BQ')


class PresenceType:
    absenz = 'Absenz'
    vorfall = 'Vorfall'


class ConfirmationStatus:
    zu_bestaetigen = 'zu bestätigen'
    entschuldigt = 'entschuldigt'
    unentschuldigt = 'unentschuldigt'


# TODO: May be incomplete
class AbsenceType:
    krankheit = 'Krankheit'
    unfall = 'Unfall'
    arzt = 'Arzt- oder Zahnarztbesuch'
    halbtag = 'Freier Halbtag'
    externe_kurse = 'Teilnahme an externen Kursen'
    andere = 'Andere Gründe'
    verspaetung = 'Verspätung'
    stoerung_des_unterrichts = 'Störung des Unterrichts'


REPORT_WORKSHEET_NAME = 'Daten - Données'
REPORT_FILENAME_PREFIX = "Praesenzinformation"