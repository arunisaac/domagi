#! /usr/bin/env python3

### domagi --- DuckDB-powered pangenome Swiss Army knife
### Copyright © 2026 Arun Isaac <arunisaac@systemreboot.net>
###
### This file is part of domagi.
###
### domagi is free software: you can redistribute it and/or modify it under the
### terms of the GNU General Public License as published by the Free Software
### Foundation, either version 3 of the License, or (at your option) any later
### version.
###
### domagi is distributed in the hope that it will be useful, but WITHOUT ANY
### WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
### FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
### details.
###
### You should have received a copy of the GNU General Public License along with
### domagi. If not, see <https://www.gnu.org/licenses/>.

import json
import os
import sys
from urllib.parse import urlsplit

from dulwich import porcelain, refs
import requests

github_releases_url = "https://api.github.com/repos/arunisaac/domagi/releases"

token = os.getenv("GITHUB_TOKEN")

match sys.argv:
    case [_, release_tarball, singularity_image, appimage]:
        pass
    case [program, *_]:
        print(f"Usage: {program} RELEASE-TARBALL SINGULARITY_IMAGE APPIMAGE")
        exit(1)

def upload_asset(session, upload_url, filepath, filename):
    with open(filepath, "rb") as f:
        session.post(urlsplit(upload_url)
                     ._replace(query=f"name={filename}")
                     .geturl(),
                     data=f.read(),
                     headers={"Content-Type": "application/octet-stream"})

# Find tag name and message.
tag = [tag for tag in porcelain.tag_list(".")
       if tag.startswith(b"v")][-1]
tag_name = tag.decode("us-ascii")
version = tag_name.removeprefix("v")
with porcelain.open_repo_closing(".") as repo:
    tag_message = repo[refs.local_tag_name(tag)].message.decode("utf-8")

with requests.Session() as s:
    s.headers.update({"Accept": "application/vnd.github+json",
                      "Authorization": f"Bearer {token}",
                      "X-GitHub-Api-Version": "2026-03-10"})
    # Create release.
    print("Creating release...")
    release = (s.post(
        github_releases_url,
        data=json.dumps({"tag_name": tag_name,
                         "name": f"domagi {version}",
                         "body": tag_message}))
               .json())
    # Upload assets.
    upload_url = urlsplit(release["upload_url"])
    upload_url = upload_url._replace(path=upload_url.path.rstrip("{"), query="").geturl()
    print("Uploading release tarball...")
    upload_asset(s, upload_url, release_tarball, f"domagi-{version}.tar.gz")
    print("Uploading singularity image...")
    upload_asset(s, upload_url, singularity_image, f"domagi-{version}.squashfs")
    print("Uploading AppImage...")
    upload_asset(s, upload_url, appimage, f"domagi-{version}.AppImage")
