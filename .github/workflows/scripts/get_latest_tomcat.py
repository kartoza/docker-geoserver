import os
import re
from pathlib import Path

import requests


def get_latest_tomcat_tag(older_versions=False):
    major = 9 if older_versions else 11
    java_version = 17 if older_versions else 21
    tag_pattern = re.compile(
        rf"^{major}\.(?P<minor>\d+)\.(?P<patch>\d+)-"
        rf"jdk{java_version}-temurin-noble$"
    )
    url = (
        "https://hub.docker.com/v2/repositories/library/tomcat/tags"
        f"?page_size=100&name={major}."
    )

    latest_tag = None
    latest_version = None

    while url:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()

        for result in data["results"]:
            tag = result["name"]
            match = tag_pattern.fullmatch(tag)
            if not match:
                continue

            version = (int(match.group("minor")), int(match.group("patch")))
            if latest_version is None or version > latest_version:
                latest_version = version
                latest_tag = tag

        url = data.get("next")

    return latest_tag


def main():
    older_versions = os.getenv("OLDER_VERSIONS", "").lower() == "true"
    tag = get_latest_tomcat_tag(older_versions)
    if not tag:
        major = 9 if older_versions else 11
        java_version = 17 if older_versions else 21
        raise RuntimeError(
            f"Could not find a Tomcat {major} JDK {java_version} "
            "Temurin Noble image tag."
        )

    series = "9 v2" if older_versions else "11"
    print(f"Latest Tomcat {series} base image: {tag}")

    github_output = Path("/github_output/github_output.txt")
    with github_output.open("a") as output:
        output.write(f"tomcat_version={tag}\n")


if __name__ == "__main__":
    main()

