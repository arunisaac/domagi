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

import subprocess
import urllib.parse

tags = [line
        for line in subprocess.run(["git", "tag"], capture_output=True).stdout.decode("us-ascii").split("\n")
        if line.startswith("v")]
version = tags[-1].removeprefix("v")
body = f"""
Hi all,

domagi {version} has been released.

domagi is a DuckDB-powered clone of odgi[1], the pangenome manipulation
tool.

[1]: https://odgi.readthedocs.io

Please find further links below.

Home page: https://forge.systemreboot.net/domagi/
PyPI page: https://pypi.org/project/domagi/
NEWS: https://git.systemreboot.net/domagi/tag/?h=v{version}

Cheers!
"""
subprocess.run(["xdg-open",
                "mailto:domagi@systemreboot.net?"
                + urllib.parse.urlencode({"subject": f"domagi {version} released",
                                          "body": body},
                                         quote_via=urllib.parse.quote)])
