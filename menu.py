#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Терминальный интерфейс для IPTV-менеджера."""
import os, sys, subprocess, glob, re
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.abspath(__file__))
os.environ['IPTV_DIR'] = os.path.expanduser('~/iptv')
sys.path.insert(0, REPO)
from iptv_tools import run_pipeline, p, load, save, probe
from concurrent.futures import ThreadPoolExecutor

LINK_AUTO   = 'https://raw.githubusercontent.com/Prikolist2021/iptv-playlist/main/ru_sorted.m3u'
LINK_LIVE   = 'https://raw.githubusercontent.com/Prikolist2021/iptv-playlist/main/ru_live.m3u'

def clear(): os.system('clear')

def header(title):
    print('\n' + '=' * 60)
    print('  ' + title)
    print('=' * 60)

def pause(): input('\n[Enter] для возврата в меню...')

def run(cmd_list, desc=''):
    print('\n>>>', ' '.join(cmd_list))
    r = subprocess.run(cmd_list, cwd=REPO)
    return r.returncode

# ---------- пункты меню ----------
def do_update_auto():
    header('Обновление авто-плейлиста (без проверки)')
    os.makedirs(os.environ['IPTV_DIR'], exist_ok=True)
    if run_pipeline(download=True):
        import shutil
        shutil.copy(p('ru_sorted.m3u'), os.path.join(REPO, 'ru_sorted.m3u'))
        n = sum(1 for l in open(os.path.join(REPO, 'ru_sorted.m3u'), encoding='utf-8') if l.startswith('#EXTINF'))
        print('\nГОТОВО: ru_sorted.m3u (%d каналов)' % n)
    pause()

def do_update_checked():
    header('Обновление + проверка доступности (--audio)')
    import shutil
    if not shutil.which('ffprobe'):
        print('НЕТ ffprobe. Установи: sudo apt install ffmpeg'); return pause()
    os.makedirs(os.environ['IPTV_DIR'], exist_ok=True)
    if not run_pipeline(download=True):
        print('Конвейер не завершился'); return pause()
    items = load(p('ru_sorted.m3u'))
    print('Проверка %d каналов, 16 потоков...' % len(items))
    with ThreadPoolExecutor(16) as ex:
        res = list(ex.map(probe, items))
    publish, dropped = [], []
    for it, (st, err) in zip(items, res):
        if st in ('ok', 'blocked', 'timeout'): publish.append(it)
        else: dropped.append('%s | %s | %s' % (st, it['name'], it['url']))
    save(p('ru_publish.m3u'), publish)
    with open(p('audio_dropped.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(dropped) + '\n')
    dst = os.path.join(REPO, 'ru_live.m3u')
    save(dst, publish) if False else None
    import shutil as _s; _s.copy(p('ru_publish.m3u'), dst)
    print('\nГОТОВО: ru_live.m3u (%d), убрано %d' % (len(publish), len(dropped)))
    pause()

def do_push():
    header('Коммит и пуш на GitHub')
    run(['git', 'add', '-A'])
    run(['git', 'status', '--short'])
    msg = input('\nСообщение коммита [update]: ').strip() or 'update'
    run(['git', 'commit', '-m', msg])
    rc = run(['git', 'push'])
    if rc != 0:
        print('\nPush отклонён — тянем изменения и повторяем...')
        run(['git', 'pull', '--rebase', 'origin', 'main'])
        run(['git', 'push'])
    pause()

def do_stats():
    header('Статистика по группам')
    rep = os.path.join(os.environ['IPTV_DIR'], 'groups_report.txt')
    if not os.path.exists(rep):
        print('Нет groups_report.txt — сначала обнови плейлист (пункт 1 или 2).')
    else:
        for line in open(rep, encoding='utf-8'):
            if line.startswith('== Сводка') or re.match(r'^\d{2} ', line.strip()) or 'Прочее' in line:
                print(line.rstrip())
    pause()

def do_tail():
    header('Хвост «99 Прочее»')
    rep = os.path.join(os.environ['IPTV_DIR'], 'groups_report.txt')
    if not os.path.exists(rep):
        print('Сначала обнови плейлист (пункт 1 или 2).'); return pause()
    lines = open(rep, encoding='utf-8').read().splitlines()
    try: i = next(k for k, l in enumerate(lines) if 'ХВОСТ' in l)
    except StopIteration: print('Секция не найдена.'); return pause()
    for l in lines[i:i+40]: print(l)
    pause()

def do_dropped():
    header('Что отсекла проверка доступности')
    f = p('audio_dropped.txt')
    if not os.path.exists(f):
        print('Нет audio_dropped.txt — запусти пункт 2.'); return pause()
    lines = open(f, encoding='utf-8').read().splitlines()
    print('Всего убрано:', len(lines))
    for l in lines[:25]: print(' ', l)
    if len(lines) > 25: print('  ... (ещё %d)' % (len(lines) - 25))
    pause()

def next_patch_name():
    existing = glob.glob(os.path.join(REPO, 'patch_*.py'))
    nums = [int(re.search(r'patch_(\d+)', x).group(1)) for x in existing if re.search(r'patch_(\d+)', x)]
    return 'patch_%03d.py' % ((max(nums) + 1) if nums else 1)

def do_make_drop_patch():
    header('Создать патч: убрать каналы по названию')
    names = input('Названия через запятую (например: Югра, ЯКУТИЯ 24): ').strip()
    if not names: return pause()
    items = [n.strip() for n in names.split(',') if n.strip()]
    fname = next_patch_name()
    body = "FORCE_DROP = ['" + "', '".join(items) + "']\n"
    # патч добавляет эти имена в FORCE_DROP через замену хвоста списка
    content = (
        "# %s: принудительное удаление по названию\n"
        "REPLACEMENTS = [\n"
        "    (\n"
        "        \"'юургу-тв', 'ютв']\",\n"
        "        \"'юургу-тв', 'ютв',\\n              '" + "', '".join(n.lower() for n in items) + "']\",\n"
        "    ),\n"
        "]\n"
    ) % fname
    path = os.path.join(REPO, fname)
    with open(path, 'w', encoding='utf-8') as f: f.write(content)
    print('\nСоздан', fname)
    run(['python3', 'apply_patch.py', fname])
    pause()

def do_check_links():
    header('Проверка ссылок на GitHub')
    import urllib.request
    for name, url in (('авто', LINK_AUTO), ('проверенный', LINK_LIVE)):
        try:
            req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'})
            code = urllib.request.urlopen(req, timeout=15).status
            print('  %-12s %s  -> %d' % (name, 'OK ' if code == 200 else '???', code))
        except Exception as e:
            print('  %-12s ОШИБКА: %s' % (name, e))
    pause()

MENU = [
    ('1', 'Обновить авто-плейлист (быстро, без проверки)', do_update_auto),
    ('2', 'Обновить + проверить доступность (--audio)',     do_update_checked),
    ('3', 'Запушить всё на GitHub',                          do_push),
    ('4', 'Статистика: каналы по группам',                   do_stats),
    ('5', 'Хвост «99 Прочее» (для новых правил)',            do_tail),
    ('6', 'Что отсекла проверка (audio_dropped)',            do_dropped),
    ('7', 'Создать патч: убрать канал по названию',          do_make_drop_patch),
    ('8', 'Проверить ссылки на GitHub (живы ли)',            do_check_links),
]

def main():
    while True:
        clear()
        header('IPTV менеджер  ·  ~/555/github')
        for k, label, _ in MENU:
            print('  %s. %s' % (k, label))
        print('  0. Выход')
        choice = input('\nВыбор: ').strip()
        if choice == '0':
            print('Пока!'); break
        for k, _, fn in MENU:
            if k == choice:
                fn(); break
        else:
            print('Неверный выбор.'); pause()

if __name__ == '__main__':
    main()
