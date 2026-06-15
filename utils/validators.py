import re

NAME_PATTERN = re.compile(r"^[A-Za-z]+(?: [A-Za-z]+)*$")
USERNAME_PATTERN = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*$")


def is_valid_name(name):
    return bool(name and NAME_PATTERN.match(name.strip()))


def is_valid_username(username):
    return bool(username and USERNAME_PATTERN.match(username))


def validate_name(name):
    name = (name or "").strip()
    if not name:
        return None, "Full name is required."
    if not is_valid_name(name):
        return None, "Name may only contain letters and spaces."
    return name, None


def validate_username(username):
    username = (username or "").strip()
    if not username:
        return None, "Username is required."
    if " " in username:
        return None, "Username cannot contain spaces."
    if username[0].isdigit():
        return None, "Username cannot start with a number."
    if not is_valid_username(username):
        return None, "Username must start with a letter and contain only letters, numbers, or underscores."
    return username, None
