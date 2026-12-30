"""Download a cached file without letting an error page become the cache."""
import os, subprocess

def fetch(url, path):
    if os.path.exists(path):
        return
    part = path + ".part"
    try:
        subprocess.run(["curl", "-sL", "--fail", "-o", part, url], check=True)
        if not os.path.getsize(part):
            raise OSError(f"{url} came back empty")
        os.rename(part, path)
    except BaseException:
        if os.path.exists(part):
            os.remove(part)
        raise
