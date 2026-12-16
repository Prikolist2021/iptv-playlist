# Патч 012: поддержка нескольких источников (агрегация)
REPLACEMENTS = [
    # 1. Заменяем одну ссылку SOURCE_URL на список SOURCES
    #    (ищем старую строку с IPTVRU2026)
    (
        "SOURCE_URL = 'https://raw.githubusercontent.com/IPTVRU2026/IPTVMIR/main/IPTV_MEGA_PLAYLIST.m3u'",
        "SOURCES = [\n"
        "    'https://raw.githubusercontent.com/IPTVRU2026/IPTVMIR/main/IPTV_MEGA_PLAYLIST.m3u',\n"
        "    'https://raw.githubusercontent.com/ipmartin/iptv/master/iptv.m3u',\n"
        "    'https://raw.githubusercontent.com/Ed-00/ipTV-Russia/main/ipTV-Russia.m3u',\n"
        "]\n"
        "SOURCE_URL = SOURCES[0]  # для совместимости\n",
    ),
    
    # 2. Меняем функцию скачивания в stage_clean, чтобы она качала всё и склеивала
    #    (ищем начало функции stage_clean)
    (
        "def stage_clean(download=True):\n"
        "    print('=== clean ===')\n"
        "    raw = p('source.m3u')\n"
        "    if download:\n"
        "        print('Скачивание:', SOURCE_URL)\n"
        "        urllib.request.urlretrieve(SOURCE_URL, raw)",
        
        "def stage_clean(download=True):\n"
        "    print('=== clean ===')\n"
        "    raw = p('source.m3u')\n"
        "    if download:\n"
        "        print('Скачивание и объединение источников...')\n"
        "        all_lines = ['#EXTM3U\\n']\n"
        "        for url in SOURCES:\n"
        "            try:\n"
        "                print(' ->', url.split('/')[-1])\n"
        "                tmp = p('tmp_src.m3u')\n"
        "                urllib.request.urlretrieve(url, tmp)\n"
        "                with open(tmp, encoding='utf-8', errors='ignore') as f:\n"
        "                    lines = f.readlines()\n"
        "                    # пропускаем первую строку #EXTM3U у каждого файла кроме первого\n"
        "                    all_lines.extend(lines[1:] if lines and lines[0].startswith('#EXTM3U') else lines)\n"
        "            except Exception as e:\n"
        "                print('    Ошибка:', e)\n"
        "        with open(raw, 'w', encoding='utf-8') as f:\n"
        "            f.writelines(all_lines)\n"
        "        print('Объединено в source.m3u')",
    ),
]
