import os
import re
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup


RELEASE_URL = "https://geoserver.org/release"


def get_geoserver_version():
    older_versions = os.getenv("OLDER_VERSIONS", "").lower() == "true"
    release_track = "maintain" if older_versions else "stable"
    url = f"{RELEASE_URL}/{release_track}/"

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    text = soup.get_text(" ", strip=True)
    version_pattern = (
        r"\b2\.\d+\.\d+\b"
        if older_versions
        else r"\b\d+\.\d+(?:\.\d+)?\b"
    )
    versions = re.findall(version_pattern, text)
    if not versions:
        return None

    return max(set(versions), key=lambda version: tuple(map(int, version.split("."))))


def main():
    older_versions = os.getenv("OLDER_VERSIONS", "").lower() == "true"
    version = get_geoserver_version()
    if not version:
        print("Could not determine the GeoServer version.")
        sys.exit(1)

    if older_versions:
        war_url = (
            "https://sourceforge.net/projects/geoserver/files/GeoServer/"
            f"{version}/geoserver-{version}-war.zip"
        )
        response = requests.get(war_url, stream=True, timeout=30)
        try:
            response.raise_for_status()
        finally:
            response.close()
        print(f"GeoServer v2 WAR is available: {war_url}")

    major, minor, bugfix = version.split(".")
    version_type = "maintained GeoServer 2" if older_versions else "GeoServer stable"
    print(f"Latest {version_type} version: {version}")

    github_output = Path("/github_output/github_output.txt")
    with github_output.open("a") as output:
        output.write(f"version={version}\n")
        output.write(f"major={major}\n")
        output.write(f"minor={minor}\n")
        output.write(f"bugfix={bugfix}\n")


if __name__ == "__main__":
    main()