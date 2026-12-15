#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Два плейлиста из одного репозитория:
  без флага : авто-режим  -> ru_sorted.m3u + README.md  (это делает GitHub Actions)
  --audio   : проверенный -> ru_live.m3u (локально на ПК, ffprobe);
              README.md и ru_sorted.m3u НЕ трогает.
"""
import os, sys, shutil
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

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

- Источник: IPTV_MEGA_PLAYLIST.m3u, скачивается автоматически.
- Фильтр: только русскоязычные РФ / Беларусь / Украина.
- Убрано: зарубежные без русской дорожки, региональные, врезки,
  таймшифты, веб-камеры, 18+, дубликаты (оставлено лучшее качество).
- В проверенном дополнительно убраны мёртвые (404/410) и без звука.
  Геоблок/таймаут НЕ считается смертью — такие каналы остаются.

Требования: Python 3.6+; для проверенного additionally ffmpeg.
"""

def main():
    now = datetime.now(timezone.utc)
    mode = 'checked' if AUDIO else 'auto'
    print('=== IPTV update:', now.strftime('%Y-%m-%d %H:%M UTC'), '| mode =', mode, '===')
    os.makedirs(os.environ['IPTV_DIR'], exist_ok=True)
    if not run_pipeline(download=True):
        print('ОШИБКА: конвейер не завершился'); return 1

    if AUDIO:
        if not shutil.which('ffprobe'):
            print('ОШИБКА: нет ffprobe. Установи: sudo apt install ffmpeg'); return 1
        items = load(p('ru_sorted.m3u'))
        print('Проверка доступности: %d каналов, 16 потоков...' % len(items))
        with ThreadPoolExecutor(16) as ex:
            res = list(ex.map(probe, items))
        publish, dropped = [], []
        for it, (st, err) in zip(items, res):
            if st in ('ok', 'blocked', 'timeout'):
                publish.append(it)
            else:
                dropped.append('%s | %s | %s' % (st, it['name'], it['url']))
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
