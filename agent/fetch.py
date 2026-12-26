"""Opens pages with the Mac's own curl, and with Chrome in the background for pages that need it."""
import hashlib, html, os, pathlib, re, shutil, subprocess
from urllib.parse import urlparse
CHROME = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "chromium"]
class FetchError(Exception): pass
def kept(fn):
    """With PAGES set to a folder, every page read is also saved there. Set REPLAY=1 as well to work from the saved copies without the internet."""
    def go(url, *a, **k):
        folder = os.environ.get("PAGES")
        if not folder: return fn(url, *a, **k)
        f = pathlib.Path(folder)/(re.sub(r"\W+","_",url)[8:60]+"_"+hashlib.md5((fn.__name__+url).encode()).hexdigest()[:8]+".html")
        if os.environ.get("REPLAY"):
            if f.exists(): return f.read_text(encoding="utf-8")
            raise FetchError("no saved copy")
        text = fn(url, *a, **k); f.parent.mkdir(exist_ok=True); f.write_text(text, encoding="utf-8"); return text
    return go
@kept
def get(url, timeout=90):
    p = subprocess.run(["curl","-sSL","--fail","--compressed","--max-time",str(timeout),
        "-A","startup-sourcing-agent/1.0 (personal research)",url], capture_output=True)
    if p.returncode: raise FetchError(p.stderr.decode(errors="replace").strip()[:200] or f"curl error {p.returncode}")
    return p.stdout.decode("utf-8", errors="replace")
@kept
def rendered(url, timeout=120):
    exe = next((x for x in CHROME if os.path.exists(x) or shutil.which(x)), None)
    if not exe: raise FetchError("Google Chrome was not found")
    try:
        p = subprocess.run([exe,"--headless=new","--disable-gpu","--virtual-time-budget=20000","--dump-dom",url],
                           capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: raise FetchError("Chrome took too long")
    return p.stdout.decode("utf-8", errors="replace")
def domain(url):
    """agnikul.in for https://www.agnikul.in/about. Used to spot the same company on two lists."""
    u = (url or "").strip().lower(); u = u if "://" in u else "https://"+u
    try: h = (urlparse(u).hostname or "").removeprefix("www.")
    except ValueError: return ""
    return "" if "." not in h or re.search(r"(linkedin|facebook|instagram|twitter|youtube|google|startupindia|wixsite|github)\.", h) else h
def describe(url):
    """One line about a company from its own home page. An empty answer is fine."""
    if not domain(url): return ""
    try: raw = get(url if "://" in url else "https://"+url, timeout=15)
    except FetchError: return ""
    tag = next((t for t in re.findall(r"<meta[^>]+>", raw, re.I) if re.search(r"""(?:name|property)=["'](?:og:)?description["']""", t, re.I)), "")
    m = re.search(r"""content=(["'])(.*?)\1""", tag, re.S|re.I) or re.search(r"(<title[^>]*>)(.*?)</title>", raw, re.S|re.I)
    return re.sub(r"\s+"," ",html.unescape(m[2])).strip()[:300] if m else ""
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
