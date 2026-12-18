# Drop into a development environment

The easiest way to get all the dependencies and development tools is to use `guix shell`.
```
guix shell -L .guix -m manifest.scm
```

# Build the C source code

Initialize the meson build directory.
```
meson setup builddir
```
Compile the C source code. Repeat this command everytime you modify the C code.
```
meson compile -C builddir
```

# Run domagi

Run domagi like so:
```
./pre-inst-env domagi <subcommand> ...
```

# Run tests

Run tests.
```
./pre-inst-env python3 -m pytest
```

# Make a release
## Bump version
Bump
- `project.version` in `pyproject.toml`
- version in `README.md` Singularity image usage instructions
- version in `README.md` AppImage usage instructions
## Tag a release
Tag a release `vx.x.x` putting news into the tag message.
```
git tag -as vx.x.x -em 'domagi x.x.x'
```
## Create a release tarball, test it, sign it and publish it on the website
Create a release tarball.
```
guix build -L .guix -f .guix/domagi-distribution.scm
```
Test it using Guix.
```
guix build --with-source=domagi=$(guix build -L .guix -f .guix/domagi-distribution.scm)/domagi-x.x.x.tar.gz -f .guix/domagi-package.scm
```
Test it on a non-Guix machine using pip.
```
mkdir domagi && cd domagi && python3 -m venv .venv && source .venv/bin/activate
pip install domagi-x.x.x.tar.gz
```
Sign it.
```
gpg --detach-sign --armor domagi-x.x.x.tar.gz
```
Publish it on the website along with the signature.
## Publish release tarball on PyPI
```
twine upload $(guix build -L .guix -f .guix/domagi-distribution.scm)/domagi-x.x.x.tar.gz
```
Verify that the release works in a virtual environment following the instructions in the README.
## Build and publish Singularity image and AppImage
Build Singularity image and AppImage.
```
guix pack -f squashfs --with-source=domagi=domagi-x.x.x.tar.gz bash --file=.guix/domagi-package.scm
guix pack -f appimage --with-source=domagi=domagi-x.x.x.tar.gz --entry-point=bin/domagi --relocatable --file=.guix/domagi-package.scm
```
Publish these as assets attached to a GitHub release.
```
GITHUB_TOKEN=<token> ./maintainers/github-release.py domagi-x.x.x.tar.gz $(guix pack -f squashfs --with-source=domagi=domagi-x.x.x.tar.gz bash --file=.guix/domagi-package.scm) $(guix pack -f appimage --with-source=domagi=domagi-x.x.x.tar.gz --entry-point=bin/domagi --relocatable --file=.guix/domagi-package.scm)
```
## Push git tags
```
git push --tags
```
## Publicize
Publicize on the domagi@systemreboot.net mailing list.

A mail template is available in `maintainers/release-email.py`. If you have your default mail client configured correctly, you can simply run `./maintainers/release-email.py` to open your mail client with the announcement e-mail filled in.

# Build the website

Build the website using Guix.
```
guix build -L .guix -f .guix/domagi-website.scm
```
Serve it using darkhttpd like below, then navigate to http://localhost:8080/domagi/ on your browser.
```
darkhttpd $(guix build -L .guix -f .guix/domagi-website.scm) --addr 127.0.0.1
```
