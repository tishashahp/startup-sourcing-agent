"""Opens pages with the Mac's own curl, and with Chrome in the background for pages that need it."""
import os, shutil, subprocess
CHROME = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "chromium"]
class FetchError(Exception): pass
def get(url, timeout=90):
    p = subprocess.run(["curl","-sSL","--fail","--compressed","--max-time",str(timeout),
        "-A","startup-sourcing-agent/1.0 (personal research)",url], capture_output=True)
    if p.returncode: raise FetchError(p.stderr.decode(errors="replace").strip()[:200] or f"curl error {p.returncode}")
    return p.stdout.decode("utf-8", errors="replace")
def rendered(url, timeout=90):
    exe = next((x for x in CHROME if os.path.exists(x) or shutil.which(x)), None)
    if not exe: raise FetchError("Google Chrome was not found")
    try:
        p = subprocess.run([exe,"--headless=new","--disable-gpu","--virtual-time-budget=15000","--dump-dom",url],
                           capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: raise FetchError("Chrome took too long")
    return p.stdout.decode("utf-8", errors="replace")
def post_json(url, body, token, timeout=320):
    """The token goes in through stdin, so it never shows in the list of running programs."""
    import json, tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(body, f)
    try:
        cfg = f'url = "{url}"\nheader = "Authorization: Bearer {token}"\nheader = "Content-Type: application/json"\ndata = "@{f.name}"\n'
        p = subprocess.run(["curl","-sS","--fail-with-body","--max-time",str(timeout),"-K","-"], input=cfg.encode(), capture_output=True)
    finally: os.unlink(f.name)
    if p.returncode: raise FetchError((p.stdout+p.stderr).decode(errors="replace")[:300])
    return json.loads(p.stdout)
def secret(name):
    """Reads a key from the macOS Keychain. Keys are never kept in these files."""
    if not shutil.which("security"): return os.environ.get(name.upper().replace("-","_"), "")
    p = subprocess.run(["security","find-generic-password","-s",name,"-w"], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""
