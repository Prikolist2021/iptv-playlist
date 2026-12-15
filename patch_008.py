# Патч 008: добавляем функцию probe (проверка доступности) в iptv_tools.py
PROBE = '''def probe(it):
    """Проверка доступности потока: ok / blocked / timeout / dead."""
    import subprocess
    cmd = ['ffprobe', '-v', 'error', '-rw_timeout', '15000000', '-analyzeduration', '5000000',
           '-probesize', '5000000', '-i', it['url'],
           '-show_entries', 'stream=codec_type', '-of', 'csv=p=0']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
    except subprocess.TimeoutExpired:
        return 'timeout', 'ffprobe timeout'
    err = r.stderr.strip()
    if r.returncode == 0 and r.stdout.strip():
        return 'ok', ''
    if re.search(r'403|Forbidden|401|Unauthorized', err):
        return 'blocked', err[:200]
    if re.search(r'404|Not Found|410|Gone', err):
        return 'dead', err[:200]
    if err:
        return 'dead', err[:200]
    return 'dead', 'поток не открылся'


'''

REPLACEMENTS = [
    (
        "def run_pipeline(download=True):",
        PROBE + "def run_pipeline(download=True):",
    ),
]
