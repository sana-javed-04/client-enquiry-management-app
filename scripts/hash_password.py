"""Generate a password hash for the team login.

Usage:  python scripts/hash_password.py
Then set the printed value as TEAM_PASSWORD_HASH in your environment
(and TEAM_USERNAME to the team username you want). Never commit a real
password or share the hash publicly.
"""

import getpass

from werkzeug.security import generate_password_hash

if __name__ == "__main__":
    password = getpass.getpass("New team password: ")
    confirm = getpass.getpass("Confirm password: ")
    if password != confirm:
        raise SystemExit("Passwords do not match.")
    if len(password) < 10:
        raise SystemExit("Please use at least 10 characters.")
    print("\nSet this in your environment:\n")
    print(f"TEAM_PASSWORD_HASH={generate_password_hash(password)}")
