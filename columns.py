def to_col_num(col_str):
    sum = 0
    for pos, letter in enumerate(reversed(col_str)):
        sum += (ord(letter) - 64) * 26**pos
    return sum - 1  # A = 0


class COL:
    person_id = to_col_num('K')
    last_name = to_col_num('L')
    first_name = to_col_num('M')
    subject = to_col_num('X')
    lesson_from = to_col_num('BA')
    lesson_to = to_col_num('BB')
    presence_type = to_col_num('BD')
    absence_type = to_col_num('BF')
    confirmation_status = to_col_num('BI')
    date_registered = to_col_num('BJ')
    semester_from_to = to_col_num('BK')
    half_day = to_col_num('BO')
    weekday = to_col_num('BP')
    calendar_week = to_col_num('BQ')
