# Usage python3 community_plugins.py 2.23.x
import requests
from bs4 import BeautifulSoup
import argparse
import re
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("version", help="GeoServer version number, e.g. 2.23.x")
parser.add_argument(
    "base_url",
    nargs="?",
    help="Direct URL of the community-latest directory",
)

args = parser.parse_args()

plugin_list_file = Path("community_plugins/community_plugins.txt")
discovery_failure_file = Path("community_plugin_discovery_failure.txt")
plugin_list_file.unlink(missing_ok=True)
discovery_failure_file.unlink(missing_ok=True)
plugin_list_file.parent.mkdir(parents=True, exist_ok=True)

url = args.base_url or (
    "https://build.geoserver.org/geoserver/%s/community-latest/" % args.version
)
url = url.rstrip("/") + "/"

try:
    response = requests.get(url, timeout=(10, 30))
    response.raise_for_status()
except requests.RequestException as error:
    reason = " ".join(str(error).splitlines())
    with discovery_failure_file.open("w") as failure_file:
        failure_file.write("__discovery__\t%s\n" % reason)
    print(
        "Community plugin discovery failed; no community plugins will be bundled: %s" % reason,
        file=sys.stderr,
    )
    sys.exit(0)

soup = BeautifulSoup(response.content, "html.parser")

major = args.version.split(".", 1)[0]
plugin_name_pattern = re.compile(
    r"^geoserver-%s\.[0-9]+\.[0-9]+-SNAPSHOT-(?P<name>.+)\.zip$"
    % re.escape(major)
)
plugin_names = []
for link in soup.find_all("a"):
    href = link.get("href")
    if href and href.endswith(".zip"):
        filename = href.rsplit("/", 1)[-1]
        match = plugin_name_pattern.fullmatch(filename)
        if match:
            plugin_names.append(match.group("name"))

if not plugin_names:
    reason = "community plugin index contained no matching GeoServer snapshot ZIP links"
    with discovery_failure_file.open("w") as failure_file:
        failure_file.write("__discovery__\t%s\n" % reason)
    print(
        "Community plugin discovery failed; no community plugins will be bundled: %s" % reason,
        file=sys.stderr,
    )
    sys.exit(0)

with plugin_list_file.open("w") as f:
    for plugin_name in plugin_names:
        f.write(plugin_name + "\n")
