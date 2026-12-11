"""Read Azure DevOps users, teams, and team membership."""

import json
import subprocess


def _run_az_json(*args):
    result = subprocess.run(
        ["az", "devops", *args, "--output", "json", "--only-show-errors"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError("Azure DevOps CLI command failed.")
    return json.loads(result.stdout)


def _items(response):
    """The CLI returns lists, sometimes wrapped in a `members` property."""
    if isinstance(response, list):
        return response
    for key in ("members", "value", "users", "teams"):
        if isinstance(response.get(key), list):
            return response[key]
    return []


def _email(record):
    identity = record.get("identity", record)
    user = record.get("user", {})
    for source in (identity, user, record):
        for key in ("emailAddress", "mailAddress", "uniqueName", "principalName"):
            value = source.get(key)
            if isinstance(value, str) and "@" in value:
                return value.strip()
    return None


def get_teams(organization, project):
    teams = _items(
        _run_az_json("team", "list",
            "--org", organization,
            "--project", project,
            "--top", "1000"
        )
    )

    for team in teams:
        response = _run_az_json("team", "list-member",
            "--team", str(team["id"]),
            "--org", organization,
            "--project", project,
            "--top", "10000",
        )
        team["member_emails"] = []
        for member in _items(response):
            email = _email(member)
            if email:
                team["member_emails"].append(email)
    return teams


def get_users(organization, teams):
    """Return project-team users, including users supplied through AAD groups."""
    response = _run_az_json("user", "list",
        "--org", organization,
        "--top", "10000"
    )
    users = {}

    for record in _items(response):
        email = _email(record)
        if email:
            users[email.casefold()] = {"email": email, "teams": []}

    for team in teams:
        for email in team["member_emails"]:
            user = users.setdefault(email.casefold(), {"email": email, "teams": []})
            user["teams"].append(team["name"])

    return [user for user in users.values() if user["teams"]]
