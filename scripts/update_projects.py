
import os
import html
import urllib.request
import json
from datetime import datetime, timezone

USERNAME = "motaohayam"
README_PATH = "README.md"

# These are already featured manually above.
EXCLUDED_REPOS = {
    USERNAME,
    "flower-recognition",
    "FinER",
    "fintech-course-ppts",
}

START_MARKER = "<!-- PROJECTS:START -->"
END_MARKER = "<!-- PROJECTS:END -->"


def get_repositories():
    url = (
        f"https://api.github.com/users/{USERNAME}/repos"
        "?per_page=100&sort=updated&type=owner"
    )

    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USERNAME,
            "Authorization": f"Bearer {os.environ.get('GITHUB_TOKEN', '')}",
        },
    )

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


def format_project(repo):
    name = html.escape(repo["name"])
    description = html.escape(
        repo.get("description") or "A project I'm working on."
    )
    language = html.escape(repo.get("language") or "Various")
    url = html.escape(repo["html_url"], quote=True)

    return f"""
<details>
<summary><b>{name}</b> <sub>· {language}</sub></summary>

{description}

<a href="{url}">view repository ↗</a>
</details>
"""


def main():
    repositories = get_repositories()

    projects = [
        repo for repo in repositories
        if not repo["fork"]
        and not repo["archived"]
        and repo["name"] not in EXCLUDED_REPOS
    ]

    projects.sort(
        key=lambda repo: repo.get("pushed_at") or "",
        reverse=True,
    )

    projects = projects[:6]

    if projects:
        content = "\n".join(
            format_project(repo) for repo in projects
        )
    else:
        content = (
            '<p align="center">'
            '<i>New projects will find their way here.</i>'
            '</p>'
        )

    with open(README_PATH, "r", encoding="utf-8") as file:
        readme = file.read()

    if START_MARKER not in readme or END_MARKER not in readme:
        raise ValueError("Project section markers were not found.")

    before, remainder = readme.split(START_MARKER, 1)
    _, after = remainder.split(END_MARKER, 1)

    updated_readme = (
        before
        + START_MARKER
        + "\n"
        + content
        + "\n"
        + END_MARKER
        + after
    )

    with open(README_PATH, "w", encoding="utf-8") as file:
        file.write(updated_readme)

    print(f"Updated README with {len(projects)} projects.")


if __name__ == "__main__":
    main()
