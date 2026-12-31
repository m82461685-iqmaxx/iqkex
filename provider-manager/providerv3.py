#!/usr/bin/env python3
"""IQKEx - OpenAI-compatible provider manager (V2 format, Termux).

Run:  python provider.py            (menu)
      python provider.py --add      add a provider (pick from presets: NVIDIA, OpenRouter, Groq ...)
      python provider.py --add nvidia   add a preset directly (also: openrouter, groq, gemini ...)
      python provider.py --presets  show the preset list
      python provider.py --rm       remove providers (also: --delete)
      python provider.py --list     show all providers (keys masked)
      python provider.py --key      change / remove an API key
      python provider.py --models   add / remove models

Menu: add provider / list all providers (keys masked) / delete providers /
      change API key / add or remove models.

Asks, one by one:
  1. Base URL
  2. Provider name
  3. API key
  4. Model name(s): type them (comma / space separated), give a .txt file path
     (one model id per line), or type  auto  to fetch the list from <baseURL>/models

Then:
  - writes the provider into ~/.config/opencode/opencode.json using the V2
    "providers" format that IQKEx reads (backup + validation, nothing else touched)
  - removes a stale V1 "provider" entry with the same id
  - runs  iqkex reload  and checks  iqkex models  to PROVE the provider was added
  - warns if another opencode.json (current / parent folder) could override it

Only the Python standard library is used.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

PACKAGE = "@opencode/ai/providers/openai-compatible"
SCHEMA = "https://iqkex.ai/config.json"

# (id, display name, base URL, note, key needed)
PRESETS = [
    ("openrouter", "OpenRouter", "https://openrouter.ai/api/v1", "free models: try  auto:free", True),
    ("nvidia", "NVIDIA NIM", "https://integrate.api.nvidia.com/v1", "build.nvidia.com key (nvapi-...)", True),
    ("groq", "Groq", "https://api.groq.com/openai/v1", "free tier", True),
    ("cerebras", "Cerebras", "https://api.cerebras.ai/v1", "free tier", True),
    ("gemini", "Google Gemini", "https://generativelanguage.googleapis.com/v1beta/openai", "free tier", True),
    ("github-models", "GitHub Models", "https://models.github.ai/inference", "token = GitHub PAT", True),
    ("huggingface", "Hugging Face", "https://router.huggingface.co/v1", "HF token", True),
    ("sambanova", "SambaNova", "https://api.sambanova.ai/v1", "", True),
    ("together", "Together AI", "https://api.together.xyz/v1", "", True),
    ("fireworks", "Fireworks AI", "https://api.fireworks.ai/inference/v1", "", True),
    ("mistral", "Mistral", "https://api.mistral.ai/v1", "", True),
    ("deepseek", "DeepSeek", "https://api.deepseek.com/v1", "", True),
    ("xai", "xAI (Grok)", "https://api.x.ai/v1", "", True),
    ("openai", "OpenAI", "https://api.openai.com/v1", "", True),
    ("anthropic", "Anthropic (OpenAI-compat)", "https://api.anthropic.com/v1", "compat layer", True),
    ("cohere", "Cohere (OpenAI-compat)", "https://api.cohere.ai/compatibility/v1", "", True),
    ("perplexity", "Perplexity", "https://api.perplexity.ai", "no /models list", True),
    ("venice", "Venice AI", "https://api.venice.ai/api/v1", "", True),
    ("ollama", "Ollama (local)", "http://localhost:11434/v1", "no key needed", False),
    ("lmstudio", "LM Studio (local)", "http://localhost:1234/v1", "no key needed", False),
]



# ----------------------------------------------------------------- helpers
def say(msg=""):
    print(msg, flush=True)


def ask(prompt, allow_empty=False):
    while True:
        try:
            value = input(prompt).strip()
        except EOFError:
            say("\n[!] Input closed. Stopping.")
            sys.exit(1)
        value = value.strip("\u200b\ufeff ").strip()
        if value or allow_empty:
            return value
        say("    (empty - please type something)")


def global_config_path():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    d = os.path.join(base, "opencode")
    os.makedirs(d, exist_ok=True)
    primary = os.path.join(d, "opencode.json")
    jsonc = os.path.join(d, "opencode.jsonc")
    if os.path.isfile(primary):
        return primary
    if os.path.isfile(jsonc):
        return jsonc
    return primary


def strip_jsonc(text):
    """Remove // and /* */ comments and trailing commas (string-safe)."""
    out, i, n = [], 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
        elif text.startswith("//", i):
            while i < n and text[i] != "\n":
                i += 1
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j == -1 else j + 2
        else:
            out.append(c)
            i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))


def load_json_file(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        raw = fh.read()
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = json.loads(strip_jsonc(raw))
    if not isinstance(data, dict):
        raise ValueError("config root is not a JSON object")
    return data


def normalize_base_url(url):
    url = url.strip().strip("'\"<>")
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    url = url.split("#")[0].split("?")[0].rstrip("/")
    for tail in ("/chat/completions", "/completions", "/models"):
        if url.lower().endswith(tail):
            url = url[: -len(tail)].rstrip("/")
    return url


def make_provider_id(name):
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "custom"


def clean_path(text):
    return os.path.expanduser(text.strip().strip("'\"").replace("\\ ", " "))


def dedupe(items):
    seen, out = set(), []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def fetch_models(base_url, api_key):
    req = urllib.request.Request(
        base_url + "/models",
        headers={"Authorization": f"Bearer {api_key}", "User-Agent": "iqkex-provider/2"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode("utf-8", "replace"))
    items = data.get("data") if isinstance(data, dict) else data
    ids = []
    for it in items or []:
        if isinstance(it, dict) and it.get("id"):
            ids.append(str(it["id"]))
        elif isinstance(it, str):
            ids.append(it)
    return dedupe(ids)


def parse_models(text, base_url, api_key):
    """Return (models_list, source_description)."""
    low = text.strip().lower()
    if low == "auto" or low.startswith("auto:"):
        ids = fetch_models(base_url, api_key)
        flt = low[5:].strip()
        if flt:
            ids = [m for m in ids if flt in m.lower()]
        return ids, f"{base_url}/models" + (f" (filter '{flt}')" if flt else "")
    candidate = clean_path(text)
    looks_like_path = (
        candidate.lower().endswith(".txt")
        or candidate.startswith(("/", "~", "./", "../"))
        or os.path.isfile(candidate)
    )
    if looks_like_path:
        if not os.path.isfile(candidate):
            hint = ""
            if candidate.startswith(("/sdcard", "/storage")):
                hint = "\n    Tip: run  termux-setup-storage  once, allow the permission, then try again."
            raise FileNotFoundError(f"File not found: {candidate}{hint}")
        with open(candidate, "r", encoding="utf-8-sig", errors="replace") as fh:
            lines = fh.read().splitlines()
        models = []
        for line in lines:
            line = line.strip().strip(",").strip()
            if not line or line.startswith("#") or line.startswith("//"):
                continue
            models.append(line.strip("'\""))
        return dedupe(models), f"file {candidate}"
    parts = [p.strip().strip("'\"") for p in re.split(r"[,\s;]+", text)]
    return dedupe([p for p in parts if p]), "typed input"


def atomic_write(path, data):
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    if os.name != "nt":
        os.fchmod(fd, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    with open(tmp, "r", encoding="utf-8") as fh:  # verify before replacing
        json.load(fh)
    os.replace(tmp, path)


def run(cmd, timeout=60):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, "command not found"
    except subprocess.TimeoutExpired:
        return 124, "timed out"


def overriding_configs(global_path):
    """opencode.json files in cwd / parent folders that IQKEx also merges."""
    found = []
    d = os.getcwd()
    gp = os.path.realpath(global_path)
    while True:
        for fn in ("opencode.json", "opencode.jsonc"):
            p = os.path.join(d, fn)
            if os.path.isfile(p) and os.path.realpath(p) != gp:
                found.append(p)
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return found


# ------------------------------------------------------------ config access
def load_config():
    path = global_config_path()
    config = {}
    if os.path.isfile(path):
        try:
            config = load_json_file(path)
        except Exception as exc:  # noqa: BLE001
            bad = f"{path}.broken-{int(time.time())}"
            shutil.copy2(path, bad)
            say(f"\n[!] Could not read existing config ({exc}).")
            say(f"    Copy saved to {bad}; starting a fresh config.")
            config = {}
    return path, config


def save_config(path, config):
    if os.path.isfile(path):
        backup = f"{path}.bak-{int(time.time())}"
        shutil.copy2(path, backup)
        if os.name != "nt":
            os.chmod(backup, 0o600)
        say(f"Backup saved: {backup}")
    atomic_write(path, config)


def mask(key):
    if not key:
        return "(none)"
    key = str(key)
    if len(key) <= 10:
        return key[:2] + "***"
    return key[:4] + "..." + key[-4:]


def collect(config):
    """[(id, 'V2'|'V1', entry)] for every provider in the config."""
    rows = []
    v2 = config.get("providers")
    if isinstance(v2, dict):
        for pid, e in v2.items():
            if isinstance(e, dict):
                rows.append((pid, "V2", e))
    v1 = config.get("provider")
    if isinstance(v1, dict):
        for pid, e in v1.items():
            if isinstance(e, dict):
                rows.append((pid, "V1", e))
    return rows


def info(entry, ver):
    box = entry.get("settings") if ver == "V2" else entry.get("options")
    box = box if isinstance(box, dict) else {}
    key = box.get("apiKey")
    if not key and entry.get("env"):
        key = "env:" + ",".join(entry["env"]) if isinstance(entry["env"], list) else "env:" + str(entry["env"])
    models = entry.get("models") if isinstance(entry.get("models"), dict) else {}
    return box.get("baseURL", "(no baseURL)"), key, models


def show_table(rows):
    if not rows:
        say("\n(no providers found in config)")
        return
    say("\n" + "=" * 52)
    for n, (pid, ver, e) in enumerate(rows, 1):
        url, key, models = info(e, ver)
        shown = key if (key and str(key).startswith("env:")) else mask(key)
        say(f"{n:>2}) {e.get('name', pid)}   [id: {pid}, {ver}]")
        say(f"     URL   : {url}")
        say(f"     Key   : {shown}")
        say(f"     Models: {len(models)}")
    say("=" * 52)


def choose_numbers(prompt, count, allow_all=True):
    """Return a sorted list of 0-based indexes, or [] if cancelled."""
    raw = ask(prompt, allow_empty=True).lower()
    if not raw or raw in ("q", "0", "cancel"):
        return []
    if allow_all and raw in ("all", "a", "*"):
        return list(range(count))
    picked = set()
    for part in re.split(r"[,\s;]+", raw):
        if not part:
            continue
        m = re.fullmatch(r"(\d+)-(\d+)", part)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            picked.update(range(min(lo, hi), max(lo, hi) + 1))
        elif part.isdigit():
            picked.add(int(part))
        else:
            say(f"   [!] ignoring '{part}'")
    valid = sorted(i - 1 for i in picked if 1 <= i <= count)
    return valid


def reload_and_check(provider_ids=None, gone_ids=None):
    """iqkex reload, then prove the result with iqkex models."""
    if shutil.which("iqkex") is None:
        say("\n[!] 'iqkex' command not found in PATH - could not verify.")
        say("    Start iqkex yourself, run  iqkex reload  then  iqkex models")
        return True
    say("\nRunning: iqkex reload ...")
    code, out = run(["iqkex", "reload"], 60)
    say(f"   exit {code}  {out.strip()[:200]}")
    say("Checking: iqkex models ...")
    code, out = run(["iqkex", "models"], 90)
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    ok = True
    for pid in provider_ids or []:
        listed = [ln for ln in lines if ln.startswith(pid + "/")]
        if listed:
            say(f"[PASS] IQKEx lists {len(listed)} model(s) of '{pid}', e.g. {listed[0]}")
        else:
            ok = False
            say(f"[FAIL] IQKEx does not list '{pid}/...' yet.")
    for pid in gone_ids or []:
        left = [ln for ln in lines if ln.startswith(pid + "/")]
        if left:
            ok = False
            say(f"[FAIL] '{pid}' still listed ({len(left)} models) - another config may define it.")
        else:
            say(f"[PASS] '{pid}' is gone from IQKEx.")
    if not ok:
        say("   Try:  iqkex service restart   then   iqkex models")
        say("   And:  iqkex debug config   (shows every config file actually loaded)")
    return ok


def warn_overrides(path):
    others = overriding_configs(path)
    if others:
        say("\n[!] Other opencode.json files are also merged by IQKEx:")
        for p in others:
            say(f"    {p}")
        say("    If something looks wrong afterwards, check these files.")


# ----------------------------------------------------------------- actions
def show_presets():
    say("\n  0) Custom OpenAI-compatible (type your own URL)")
    for n, (pid, name, url, note, _) in enumerate(PRESETS, 1):
        extra = f"  - {note}" if note else ""
        say(f"  {n:>2}) {name}{extra}")


def pick_preset(arg=None):
    """Return a preset tuple, or None for custom."""
    if arg:
        a = arg.lower()
        for p in PRESETS:
            if a in (p[0], p[1].lower()):
                return p
        say(f"   [!] unknown preset '{arg}' - choose from the list")
    say("\n--- ADD PROVIDER ---")
    say("Pick a provider (all use the OpenAI-compatible package):")
    show_presets()
    while True:
        raw = ask("\nNumber (0 = custom, Enter = cancel): ", allow_empty=True)
        if not raw:
            return "cancel"
        if raw == "0":
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(PRESETS):
            return PRESETS[int(raw) - 1]
        for p in PRESETS:
            if raw.lower() in (p[0], p[1].lower()):
                return p
        say("   (not in the list)")


def add_provider(preset_arg=None):
    preset = pick_preset(preset_arg)
    if preset == "cancel":
        say("Cancelled.")
        return

    if preset:
        pid0, name, url, note, need_key = preset
        base_url = normalize_base_url(ask(f"\n1) Base URL [{url}]: ", allow_empty=True) or url)
        say(f"   -> {base_url}")
        name = ask(f"\n2) Provider name [{name}]: ", allow_empty=True) or name
    else:
        need_key = True
        base_url = normalize_base_url(ask("\n1) Base URL (e.g. https://api.example.com/v1): "))
        say(f"   -> {base_url}")
        name = ask("\n2) Provider name: ")

    path, config = load_config()
    provider_id = make_provider_id(name)
    if preset and name == preset[1]:
        provider_id = preset[0]  # short stable id, e.g. nvidia, openrouter
    existing_ids = {pid for pid, _, _ in collect(config)}
    if provider_id in existing_ids:
        say(f"\n'{provider_id}' already exists.")
        say("  1) Update it (new key / extra models)")
        say("  2) Add as a separate account (own key, new id)")
        c = ask("Choose [2]: ", allow_empty=True) or "2"
        while c not in ("1", "2"):
            say("   Please choose 1 (replace/update) or 2 (new account).")
            c = ask("Choose [2]: ", allow_empty=True) or "2"
        if c == "2":
            n = 2
            while f"{provider_id}-{n}" in existing_ids:
                n += 1
            provider_id = f"{provider_id}-{n}"
            name = f"{name} {n}"
    say(f"   -> id: {provider_id}")

    if need_key:
        api_key = ask("\n3) API key: ")
    else:
        api_key = ask("\n3) API key (Enter = none needed): ", allow_empty=True) or "local"

    while True:
        say("\n4) Model name(s) - type them (comma/space separated)")
        say("   OR a .txt file path (one model per line)")
        say("   OR  auto  = fetch all from the provider,  auto:word = only ids containing 'word'")
        raw = ask("   Models / file path / auto: ")
        try:
            models, source = parse_models(raw, base_url, api_key)
        except Exception as exc:  # noqa: BLE001
            say(f"   [!] {exc}")
            continue
        if not models:
            say("   [!] No model names found. Try again.")
            continue
        say(f"   -> {len(models)} model(s) from {source}")
        break

    config.setdefault("$schema", SCHEMA)
    providers = config.get("providers")
    if not isinstance(providers, dict):
        providers = {}
        config["providers"] = providers

    old = providers.get(provider_id)
    if not isinstance(old, dict):
        old = {}
    existing = old.get("models") if isinstance(old.get("models"), dict) else {}
    added = 0
    for model_id in models:
        if model_id not in existing:
            existing[model_id] = {"name": model_id}
            added += 1
    settings = old.get("settings") if isinstance(old.get("settings"), dict) else {}
    settings["baseURL"] = base_url
    settings["apiKey"] = api_key
    entry = dict(old)
    entry.pop("env", None)
    entry.update({"name": name, "package": PACKAGE, "settings": settings, "models": existing})
    providers[provider_id] = entry

    v1 = config.get("provider")
    if isinstance(v1, dict) and provider_id in v1:
        del v1[provider_id]
        if not v1:
            del config["provider"]
        say("Removed old V1 'provider' entry with the same id.")

    save_config(path, config)
    say("\n" + "-" * 52)
    say("Config written")
    say(f"  File     : {path}")
    say(f"  Provider : {name}  (id: {provider_id})")
    say(f"  Base URL : {base_url}")
    say(f"  Models   : {len(existing)} total ({added} new)")
    say("-" * 52)
    warn_overrides(path)
    if reload_and_check([provider_id]):
        say("\nNow open iqkex -> /models -> " + name)
        say("(If the TUI was already open, close it and start it again.)")


def list_providers():
    path, config = load_config()
    say(f"\nConfig: {path}")
    show_table(collect(config))
    warn_overrides(path)


def pick_one(config, title):
    rows = collect(config)
    if not rows:
        say("\n(no providers found in config)")
        return None, None
    show_table(rows)
    idx = choose_numbers(f"{title} - number (Enter = cancel): ", len(rows), allow_all=False)
    if not idx:
        say("Cancelled.")
        return None, None
    return rows, idx[0]


def delete_providers():
    say("\n--- DELETE PROVIDERS ---")
    path, config = load_config()
    rows = collect(config)
    if not rows:
        say("\n(no providers found in config)")
        return
    show_table(rows)
    idx = choose_numbers("Delete which? numbers like 1,3 or 2-4 or all (Enter = cancel): ", len(rows))
    if not idx:
        say("Cancelled.")
        return
    say("\nWill delete:")
    for i in idx:
        pid, ver, e = rows[i]
        say(f"  - {e.get('name', pid)}  [{pid}, {ver}]")
    if ask("Type  yes  to confirm: ", allow_empty=True).lower() not in ("y", "yes"):
        say("Cancelled. Nothing changed.")
        return

    gone = []
    for i in idx:
        pid, ver, e = rows[i]
        section = "providers" if ver == "V2" else "provider"
        sec = config.get(section)
        if isinstance(sec, dict) and pid in sec:
            del sec[pid]
            gone.append(pid)
            if not sec:
                del config[section]
    gone_set = set(gone)
    # clear defaults that point at a deleted provider
    for field in ("model", "small_model"):
        val = config.get(field)
        if isinstance(val, str) and val.split("/", 1)[0] in gone_set:
            del config[field]
            say(f"Also cleared default '{field}' ({val}) - it pointed to a deleted provider.")
    save_config(path, config)
    say(f"\nDeleted {len(gone)} provider(s): {', '.join(gone)}")
    warn_overrides(path)
    # an id still defined as V1/V2 sibling is not really gone
    remaining = {pid for pid, _, _ in collect(config)}
    reload_and_check(gone_ids=[g for g in gone_set if g not in remaining])


def change_key():
    say("\n--- CHANGE / ADD / REMOVE API KEY ---")
    path, config = load_config()
    rows, i = pick_one(config, "Which provider")
    if i is None:
        return
    pid, ver, e = rows[i]
    box_name = "settings" if ver == "V2" else "options"
    box = e.get(box_name)
    if not isinstance(box, dict):
        box = {}
        e[box_name] = box
    url, key, _ = info(e, ver)
    say(f"\n{e.get('name', pid)}   current key: {mask(box.get('apiKey')) if box.get('apiKey') else (key or '(none)')}")
    say("  1) Set / replace key")
    say("  2) Remove key (delete it from the config)")
    say("  3) Use an environment variable instead of storing the key")
    c = ask("Choose (Enter = cancel): ", allow_empty=True)
    if c == "1":
        box["apiKey"] = ask("New API key: ")
        e.pop("env", None)
        say("Key updated.")
    elif c == "2":
        if ask("Type  yes  to remove the key: ", allow_empty=True).lower() not in ("y", "yes"):
            say("Cancelled.")
            return
        box.pop("apiKey", None)
        e.pop("env", None)
        say("Key removed (provider kept, but it has no key now).")
    elif c == "3":
        default = re.sub(r"[^A-Z0-9]+", "_", pid.upper()).strip("_") + "_API_KEY"
        var = ask(f"Variable name [{default}]: ", allow_empty=True) or default
        box.pop("apiKey", None)
        e["env"] = [var]
        say(f"Now reads the key from ${var}. Before starting iqkex run:  export {var}=\"your-key\"")
    else:
        say("Cancelled.")
        return
    save_config(path, config)
    reload_and_check([pid])


def edit_models():
    say("\n--- ADD / REMOVE MODELS ---")
    path, config = load_config()
    rows, i = pick_one(config, "Which provider")
    if i is None:
        return
    pid, ver, e = rows[i]
    models = e.get("models") if isinstance(e.get("models"), dict) else {}
    e["models"] = models
    url, _, _ = info(e, ver)
    say(f"\n{e.get('name', pid)}  -  {len(models)} model(s)")
    say("  1) List models")
    say("  2) Add models (type / .txt path / auto)")
    say("  3) Remove models")
    c = ask("Choose (Enter = cancel): ", allow_empty=True)
    if c == "1":
        for n, m in enumerate(models, 1):
            say(f"  {n:>3}) {m}")
        return
    if c == "2":
        box = e.get("settings") if ver == "V2" else e.get("options")
        key = (box or {}).get("apiKey", "")
        raw = ask("Models / file path / auto: ")
        try:
            new, source = parse_models(raw, normalize_base_url(url), key)
        except Exception as exc:  # noqa: BLE001
            say(f"[!] {exc}")
            return
        added = 0
        for m in new:
            if m not in models:
                models[m] = {"name": m}
                added += 1
        say(f"{added} new model(s) from {source}")
    elif c == "3":
        names = list(models)
        if not names:
            say("(no models)")
            return
        for n, m in enumerate(names, 1):
            say(f"  {n:>3}) {m}")
        idx = choose_numbers("Remove which? numbers like 1,3 or 2-4 or all (Enter = cancel): ", len(names))
        if not idx:
            say("Cancelled.")
            return
        if ask(f"Type  yes  to remove {len(idx)} model(s): ", allow_empty=True).lower() not in ("y", "yes"):
            say("Cancelled.")
            return
        for k in idx:
            models.pop(names[k], None)
        say(f"Removed {len(idx)} model(s).")
    else:
        say("Cancelled.")
        return
    save_config(path, config)
    reload_and_check([pid] if models else [])


# -------------------------------------------------------------------- main
ACTIONS = {
    "1": ("Add provider (NVIDIA, OpenRouter, Groq, custom ...)", add_provider, "add"),
    "2": ("List all providers (with keys, masked)", list_providers, "list"),
    "3": ("Delete providers", delete_providers, "delete"),
    "4": ("Change / remove API key", change_key, "key"),
    "5": ("Add / remove models", edit_models, "models"),
}


def main():
    if len(sys.argv) > 1:
        want = sys.argv[1].lower().lstrip("-")
        if want == "presets":
            show_presets()
            return 0
        if want == "add":
            try:
                add_provider(sys.argv[2] if len(sys.argv) > 2 else None)
            except (KeyboardInterrupt, EOFError):
                say("\n(cancelled)")
            return 0
        aliases = {"rm": "delete", "remove": "delete", "del": "delete", "ls": "list"}
        want = aliases.get(want, want)
        for _, (_, fn, word) in ACTIONS.items():
            if want == word:
                try:
                    fn()
                except (KeyboardInterrupt, EOFError):
                    say("\n(cancelled)")
                return 0
        say("Usage: python provider.py [--add [preset] | --rm | --list | --key | --models | --presets]")
        return 2
    while True:
        say("\n" + "=" * 52)
        say("  IQKEx  -  Provider manager")
        say("=" * 52)
        for k, (label, _, _) in ACTIONS.items():
            say(f"  {k}) {label}")
        say("  0) Exit")
        c = ask("\nChoose: ", allow_empty=True)
        if c in ("0", "q", "exit", ""):
            say("Bye.")
            return 0
        if c in ACTIONS:
            try:
                ACTIONS[c][1]()
            except (KeyboardInterrupt, EOFError):
                say("\n(cancelled)")
            except Exception as exc:  # noqa: BLE001
                say(f"\n[!] Error: {exc}")
        else:
            say("   (choose 0-5)")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        say("\nCancelled.")
        sys.exit(130)
