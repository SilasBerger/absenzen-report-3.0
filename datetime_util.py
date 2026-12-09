class _Weekdays:
    MON = 0
    TUE = 1
    WED = 2
    THU = 3
    FRI = 4
    SAT = 5
    SUN = 6


def _days_between(dt_a, dt_b):
    if dt_a is None or dt_b is None:
        return None
    if dt_a > dt_b:
        tmp = dt_a
        dt_a = dt_b
        dt_b = tmp
    return (dt_b.date() -  dt_a.date()).days


def is_consecutive(dt_a, dt_b, bridge_weekend = True):
    delta_days = _days_between(dt_a, dt_b)
    if delta_days is None:
        return False
    if delta_days <= 1:
        return True
    if bridge_weekend and dt_a.weekday() == _Weekdays.FRI and dt_b.weekday() == _Weekdays.MON and delta_days == 3:
        return True
    return False


def swiss_date(dt):
    return dt.strftime('%d.%m.%Y')