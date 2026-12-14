# Патч 005: проверка только на доступность (без анализа аудиодорожки)
REPLACEMENTS = [
    # 1. Убираем выбор только аудио-потока
    (
        "'-i', it['url'], '-select_streams', 'a',",
        "'-i', it['url'],",
    ),
    # 2. Доступен = ffprobe открыл поток
    (
        "    if 'audio' in r.stdout: return 'ok', ''",
        "    if r.returncode == 0 and r.stdout.strip(): return 'ok', ''",
    ),
    # 3. Больше не выделяем 'без звука'
    (
        "    return 'noaudio', 'нет аудиопотока'",
        "    return 'dead', 'поток не открылся'",
    ),
]
