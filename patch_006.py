# Патч 006: фильтрация операторских заглушек и тестовых каналов
REPLACEMENTS = [
    # 1. Добавляем паттерны заглушек в WEBCAM_URL (используем как универсальный фильтр мусора)
    (
        "WEBCAM_URL  = re.compile(r'camsh\\.gts\\.tv|cctv\\.|video\\.iluki\\.ru|city\\.vtvn\\.ru|/hls_\\d+_\\d+/|forpost\\d*\\.ru|/hls/\\d{3,}/|ott\\.watch/stream/|\\.tv/video\\.m3u8\\?token=|\\.tv/video\\.m3u8\\?.*&token=|iptvplay|bozztv\\.com', re.I)",
        "WEBCAM_URL  = re.compile(r'camsh\\.gts\\.tv|cctv\\.|video\\.iluki\\.ru|city\\.vtvn\\.ru|/hls_\\d+_\\d+/|forpost\\d*\\.ru|/hls/\\d{3,}/|ott\\.watch/stream/|\\.tv/video\\.m3u8\\?token=|\\.tv/video\\.m3u8\\?.*&token=|iptvplay|bozztv\\.com|/test/|/logo/|/placeholder/|/static/|/info/|/service/|/technical/|/anim/|/animation/|/no_signal/|/blank/|/black/|/color_bar/', re.I)",
    ),
    # 2. Добавляем паттерны заглушек в ADULT (используем как универсальный фильтр мусора по имени)
    (
        r"ADULT       = re.compile\(r'18\+\|\\bxxx\\b\|\\badult\\b\|эротик\|для взрослых\|porn\|365 дней\|ночной\|playboy\|браззерс\|бразерс\|бразерз\|naked\|nude\|секс\|порн\|intim', re\.I\)",
        r"ADULT       = re.compile(r'18\+|\bxxx\b|\badult\b|эротик|для взрослых|porn|365 дней|ночной|playboy|браззерс|бразерс|бразерз|naked|nude|секс|порн|intim|тест|test|заглушка|placeholder|logo|анимация|статика|no signal|нет сигнала|инфо|info|служебный|service|технический|technical', re.I)",
    ),
]
