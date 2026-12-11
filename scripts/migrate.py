"""Migrate Azure DevOps project-team users to a GitHub organization."""

import os
import sys

import ado
import github
from cli import CommandError


def main():
    # organization = os.environ["ADO_ORG"]
    organization = os.environ.get("ADO_ORG_URL")
    project = os.environ.get("ADO_PROJECT")
    github_organization = os.environ.get("GH_ORG")
    user_contains = os.environ.get("ENV_USER_CONTAINS", "").strip().casefold()
    apply = os.environ.get("APPLY_CHANGES", "false").casefold() == "true"

    print(f"ADO_ORG={organization}", flush=True)
    print(f"ADO_PROJECT={project}", flush=True)
    print(f"GH_ORG={github_organization}", flush=True)
    print(f"ENV_USER_CONTAINS={user_contains}", flush=True)
    print(f"APPLY_CHANGES={apply}", flush=True)

    if not user_contains:
        raise ValueError("Set ENV_USER_CONTAINS to an email substring or '*'.")

    teams = ado.get_teams(organization, project)
    users = ado.get_users(organization, teams)
    if user_contains != "*":
        users = [user for user in users if user_contains in user["email"].casefold()]
    if not users:
        raise ValueError("ENV_USER_CONTAINS did not match any project-team users.")

    # Only process teams represented by users selected by the filter.
    team_names = {name for user in users for name in user["teams"]}
    teams = [team for team in teams if team["name"] in team_names]

    existing_teams = {
        team["name"].casefold(): team for team in github.get_teams(github_organization)
    }
    github_teams = {}

    for team in teams:
        name = team["name"]
        existing = existing_teams.get(name.casefold())
        if existing:
            github_teams[name] = existing
        elif apply:
            print(f"Create GitHub team: {name}")
            github_teams[name] = github.create_team(github_organization, name)
        else:
            print(f"Create GitHub team: {name}")

    failed_invites = []
    for user in users:
        names = user["teams"]
        team_ids = [github_teams[name]["id"] for name in names if name in github_teams]
        print(f"Invite GitHub user: {user['email']} ({', '.join(names)})")
        if apply:
            try:
                github.invite_user(github_organization, user["email"], team_ids)
            except CommandError as error:
                if error.http_status != 422:
                    raise
                failed_invites.append(user)

    print(f"Users: {len(users)}; teams: {len(teams)}; apply: {apply}")

    if failed_invites:
        print("Users requiring manual follow-up:")
        for user in failed_invites:
            print(f"- {user['email']} ({', '.join(user['teams'])})")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, RuntimeError) as error:
        print(f"Migration stopped: {error}", file=sys.stderr)
        raise SystemExit(1)
#
