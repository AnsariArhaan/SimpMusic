"""Assemble stock SimpMusic 2.8.0 for Arhaan's personal build.

No voice-control and no liked-songs sorting code is applied here: this build is
upstream 2.8.0 plus the personal base patch in patches/v280-personal-base.patch
(personal .dev package id, personal signing config, version code 71, FOSS build,
and removal of the unofficial-build check).
"""
import os
import pathlib
import subprocess

APP_COMMIT = "d21029343cb953505b2adeb94a9713dc121cef46"
CORE_COMMIT = "7f5fa88fdd427b9733fa645319e11da13f25471d"
PATCH = "patches/v280-personal-base.patch"

root = pathlib.Path(os.environ["GITHUB_WORKSPACE"])
out = root / "prepared"
out.mkdir(exist_ok=True)

subprocess.run(
    ["git", "fetch", "--no-tags", "https://github.com/maxrave-dev/SimpMusic.git", APP_COMMIT],
    check=True,
    cwd=root,
)
with subprocess.Popen(["git", "archive", APP_COMMIT], stdout=subprocess.PIPE, cwd=root) as p:
    subprocess.run(["tar", "-x", "-C", str(out)], stdin=p.stdout, check=True)
    assert p.wait() == 0

subprocess.run(
    ["git", "clone", "--filter=blob:none", "--no-checkout",
     "https://github.com/maxrave-dev/core.git", str(out / "core")],
    check=True,
)
subprocess.run(["git", "checkout", "--detach", CORE_COMMIT], cwd=out / "core", check=True)

# The only source change this build carries.
subprocess.run(["patch", "-p1", "--fuzz=0", "-i", str(root / PATCH)], cwd=out, check=True)

(out / "PERSONAL-UPDATE-NOTES.md").write_text(f"""# Personal SimpMusic 2.8.0 build

Upstream source: maxrave-dev/SimpMusic v2.8.0 {APP_COMMIT}
Core source: maxrave-dev/core {CORE_COMMIT}
Personal base patch: {PATCH}

This build is stock upstream 2.8.0 with the minimum needed to install over the
personal app on this phone:

- package id com.maxrave.simpmusic.dev, signed with the same personal key
- version code 71
- FOSS build (no Sentry)
- the unofficial-build signature check removed, so the personal signature is not
  reported as an unofficial app. No official signature is forged.
- Commons IO 2.22.0 instead of 2.5 (dependency security update)

It contains no voice-control code and no liked-songs sorting code. Those live in
the arhaan/voice-* branches and their patch files, untouched.

All upstream and third-party licences and credits are retained. This is not an
official SimpMusic release.
""")

print("prepared stock 2.8.0 with the personal base patch")
