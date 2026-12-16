# Патч 012: агрегация нескольких источников
REPLACEMENTS = [
    (
        "def download_playlist(url='https://raw.githubusercontent.com/IPTVRU2026/IPTVMIR/main/IPTV_MEGA_PLAYLIST.m3u'):",
        "SOURCES = [\n"
        "    'https://raw.githubusercontent.com/IPTVRU2026/IPTVMIR/main/IPTV_MEGA_PLAYLIST.m3u',\n"
        "    'https://raw.githubusercontent.com/ipmartin/iptv/master/iptv.m3u',\n"
        "    'https://raw.githubusercontent.com/Ed-00/ipTV-Russia/main/ipTV-Russia.m3u',\n"
        "]\n\n"
        "def download_playlist(url=None):\n"
        "    import urllib.request\n"
        "    raw = p('IPTV_MEGA_PLAYLIST.m3u')\n"
        "    all_lines = ['#EXTM3U\\n']\n"
        "    for src_url in SOURCES:\n"
        "        try:\n"
        "            print(' -> Скачивание:', src_url.split('/')[-1])\n"
        "            tmp = p('tmp_src.m3u')\n"
        "            urllib.request.urlretrieve(src_url, tmp)\n"
        "            with open(tmp, encoding='utf-8', errors='ignore') as f:\n"
        "                lines = f.readlines()\n"
        "                if lines and lines[0].startswith('#EXTM3U'):\n"
        "                    all_lines.extend(lines[1:])\n"
        "                else:\n"
        "                    all_lines.extend(lines)\n"
        "        except Exception as e:\n"
        "            print('    Ошибка:', e)\n"
        "    with open(raw, 'w', encoding='utf-8') as f:\n"
        "        f.writelines(all_lines)\n"
        "    print('Объединено %d источников в IPTV_MEGA_PLAYLIST.m3u' % len(SOURCES))\n"
        "    return True\n\n"
        "def _old_download_playlist_stub(url=None):",
    ),
]
