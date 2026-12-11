"""Create GitHub teams and invite users to an organization."""

import json
import subprocess


def _run_gh_json(*args, body=None):
    result = subprocess.run(
        ["gh", "api", *args],
        input=json.dumps(body) if body is not None else None,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError("GitHub CLI command failed.")
    return json.loads(result.stdout) if result.stdout.strip() else None


def get_teams(organization):
    pages = _run_gh_json(
        "--paginate", "--slurp", f"orgs/{organization}/teams?per_page=100"
    )
    if pages and isinstance(pages[0], list):
        return [team for page in pages for team in page]
    return pages or []


def create_team(organization, name):
    return _run_gh_json(
        "--method",
        "POST",
        f"orgs/{organization}/teams",
        "--input",
        "-",
        body={"name": name, "privacy": "closed"},
    )


def invite_user(organization, email, team_ids):
    """Invite a GitHub account by email and attach it to teams."""
    return _run_gh_json(
        "--method", "POST",
        f"orgs/{organization}/invitations",
        "--input", "-", body={"email": email, "role": "direct_member", "team_ids": team_ids},
    )
#
