#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Два плейлиста + прогресс-бар проверки доступности."""
import os, sys, shutil, time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO = os.path.dirname(os.path.abspath(__file__))
os.environ['IPTV_DIR'] = os.path.expanduser('~/iptv')
sys.path.insert(0, REPO)
from iptv_tools import run_pipeline, p, load, save, probe

AUDIO = '--audio' in sys.argv

README = """# IPTV playlist (auto-update)

Последнее авто-обновление: {now} UTC
Каналов в авто-плейлисте: {n}

## Две постоянные ссылки

Авто (без проверки, обновляет GitHub Actions по понедельникам):
https://raw.githubusercontent.com/Prikolist2021/iptv-playlist/main/ru_sorted.m3u

Проверенный (ffprobe на ПК, обновляется вручную):
https://raw.githubusercontent.com/Prikolist2021/iptv-playlist/main/ru_live.m3u

## Что внутри

- Источники: 3 плейлиста (IPTVRU2026 + ngrch + iptv-org), ~20000 каналов.
- Фильтр: только русскоязычные РФ / Беларусь / Украина.
- Убрано: зарубежные, региональные, веб-камеры, 18+, дубликаты.
- В проверенном дополнительно убраны мёртвые (404/410).
  Геоблок/таймаут НЕ считается смертью.

Требования: Python 3.6+; для проверенного additionally ffmpeg.
"""

def progress_bar(done, total, width=40):
    pct = done / total if total else 1
    filled = int(width * pct)
    bar = '=' * filled + '>' + ' ' * (width - filled - 1)
    sys.stdout.write('\r  [%s] %d%% (%d/%d)' % (bar, int(pct*100), done, total))
    sys.stdout.flush()

def main():
    now = datetime.now(timezone.utc)
    mode = 'checked' if AUDIO else 'auto'
    print('=== IPTV update:', now.strftime('%Y-%m-%d %H:%M UTC'), '| mode =', mode, '===')
    os.makedirs(os.environ['IPTV_DIR'], exist_ok=True)
    if not run_pipeline(download=True):
        print('ОШИБКА: конвейер не завершился'); return 1

    if AUDIO:
        if not shutil.which('ffprobe'):
            print('ОШИБКА: нет ffprobe. sudo apt install ffmpeg'); return 1
        items = load(p('ru_sorted.m3u'))
        total = len(items)
        print('Проверка доступности: %d каналов, 16 потоков...' % total)
        publish, dropped = [], []
        done = 0
        t0 = time.time()
        with ThreadPoolExecutor(16) as ex:
            futures = {ex.submit(probe, it): it for it in items}
            for future in as_completed(futures):
                it = futures[future]
                st, err = future.result()
                if st in ('ok', 'blocked', 'timeout'):
                    publish.append(it)
                else:
                    dropped.append('%s | %s | %s' % (st, it['name'], it['url']))
                done += 1
                progress_bar(done, total)
        elapsed = time.time() - t0
        print('\n  Готово за %.1f сек' % elapsed)
        save(p('ru_publish.m3u'), publish)
        with open(p('audio_dropped.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(dropped) + '\n')
        print('Проверка: оставлено %d, убрано %d' % (len(publish), len(dropped)))
        src, dstname = p('ru_publish.m3u'), 'ru_live.m3u'
    else:
        src, dstname = p('ru_sorted.m3u'), 'ru_sorted.m3u'

    dst = os.path.join(REPO, dstname)
    shutil.copy(src, dst)
    with open(dst, encoding='utf-8') as f:
        n = sum(1 for l in f if l.startswith('#EXTINF'))
    if not AUDIO:
        with open(os.path.join(REPO, 'README.md'), 'w', encoding='utf-8') as f:
            f.write(README.format(now=now.strftime('%Y-%m-%d %H:%M'), n=n))
    print('ГОТОВО: %s (%d каналов)' % (dstname, n))
    return 0

if __name__ == '__main__':
    sys.exit(main())
