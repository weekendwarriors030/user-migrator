"""Create GitHub teams and invite users to an organization."""

from cli import run_json


def _run_gh_json(*args, body=None):
    return run_json(["gh", "api", *args], request_body=body)


def get_teams(organization):
    pages = _run_gh_json(
        "--paginate", f"orgs/{organization}/teams?per_page=100"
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
