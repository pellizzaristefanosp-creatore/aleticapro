"""Pezzi in comune tra gli script del reel."""
import os, re, subprocess

PLUGIN = os.path.expanduser("~/.claude/plugins/marketplaces/hyperframes")
LANCIO = os.path.join(PLUGIN, "skills/hyperframes/scripts/plugin-cli.mjs")
VENV_PY = os.environ.get("REEL_PYTHON", "/home/user/reel-studio/.venv/bin/python3")


def env():
    e = dict(os.environ)
    # nessuna nota d'uso verso HeyGen; Kokoro gira con il Python del venv
    e.update({"HYPERFRAMES_TELEMETRY": "0", "DO_NOT_TRACK": "1", "HYPERFRAMES_PYTHON": VENV_PY})
    return e


def cli(args, cwd, timeout=1800):
    r = subprocess.run(["node", LANCIO, *args], cwd=cwd, env=env(), capture_output=True,
                       text=True, timeout=timeout)
    return (r.stdout or "") + (r.stderr or "")


def durata(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip())


def pronuncia_token(tok, mappa):
    """Sostituisce una parola con la sua grafia fonetica, tenendo la punteggiatura attaccata."""
    m = re.match(r"^(\W*)(.*?)([.,;:!?…\"»)]*)$", tok)
    pre, nucleo, post = m.groups()
    for k, v in mappa.items():  # prima la parola intera con i suoi segni, es. "/reel"
        if (pre + nucleo).lower() == k.lower():
            return v + post
    for k, v in mappa.items():
        if nucleo.lower() == k.lower():
            return pre + v + post
    return tok


def normalizza(tok):
    t = tok.lower()
    t = re.sub(r"[^\wàèéìòóù]", "", t)
    return t
