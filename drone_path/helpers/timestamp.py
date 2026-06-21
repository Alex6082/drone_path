def parse_timestamp(value: str) -> float:
    """
    Parses a timestamp string into a float total number of seconds.
    The input format of "MM:SS" or "HH:MM:SS" or direct float value (seconds).

    raises ValueError: If the input string does not match the expected timestamp formats.
    """
    value = value.strip()

    if ":" not in value:
        return float(value)

    parts = value.split(":")

    if len(parts) == 2:  # MM:SS
        minutes, seconds = map(int, parts)
        return minutes * 60 + seconds

    if len(parts) == 3:  # HH:MM:SS
        hours, minutes, seconds = map(int, parts)
        return hours * 3600 + minutes * 60 + seconds

    raise ValueError("Invalid timestamp format")
