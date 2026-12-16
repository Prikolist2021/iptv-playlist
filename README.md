# IPTV playlist (auto-update)

Последнее авто-обновление: 2026-12-16 16:41 UTC
Каналов в авто-плейлисте: 993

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
