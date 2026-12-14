# Патч 003: блокировка пиратских URL + расширенный фильтр иностранных каналов
REPLACEMENTS = [
    # 1. WEBCAM_URL: добавляем пиратские агрегаторы
    (
        "WEBCAM_URL  = re.compile(r'camsh\\.gts\\.tv|cctv\\.|video\\.iluki\\.ru|city\\.vtvn\\.ru|/hls_\\d+_\\d+/|forpost\\d*\\.ru|/hls/\\d{3,}/', re.I)",
        "WEBCAM_URL  = re.compile(r'camsh\\.gts\\.tv|cctv\\.|video\\.iluki\\.ru|city\\.vtvn\\.ru|/hls_\\d+_\\d+/|forpost\\d*\\.ru|/hls/\\d{3,}/|ott\\.watch/stream/|\\.tv/video\\.m3u8\\?token=|\\.tv/video\\.m3u8\\?.*&token=|iptvplay|bozztv\\.com', re.I)",
    ),
    # 2. ADULT: добавляем 365 дней и эротику
    (
        "ADULT       = re.compile(r'18\\+|\\bxxx\\b|\\badult\\b|эротик|для взрослых|porn', re.I)",
        "ADULT       = re.compile(r'18\\+|\\bxxx\\b|\\badult\\b|эротик|для взрослых|porn|365 дней|ночной|playboy|браззерс|бразерс|бразерз|naked|nude|секс|порн|intim', re.I)",
    ),
]

REGEX_PATCHES = [
    # 3. FOREIGN_GROUP: добавляем европейские страны
    (
        r"FOREIGN_GROUP = re\.compile\(r'турци\|турецк\|армени\|armenia\|азербайдж\|azerb\|грузия\|georgia\|казахстан\|kazakh\|узбекистан\|uzbek\|молдов\|молдав\|литва\|латвия\|эстони\|германи\|german\|франци\|france\|испани\|spain\|итали\|italy\|индия\|\\bindia\\b\|китай\|china\|корея\|korea\|япони\|japan\|араб\|arab\|израил\|israel\|\\busa\\b\|америк\|britain\|великобрит\|польш\|poland\|румын\|romania\|болгари\|сербия\|хорвати\|греция\|туркмен\|таджики\|киргиз\|чехия\|czech\|словак\|венгр\|нидерланд\|португал\|бразил\|зарубеж\|zarub', re\.I\)",
        "FOREIGN_GROUP = re.compile(r'турци|турецк|армени|armenia|азербайдж|azerb|грузия|georgia|казахстан|kazakh|узбекистан|uzbek|молдов|молдав|литва|латвия|эстони|германи|german|франци|france|испани|spain|итали|italy|индия|\\bindia\\b|китай|china|корея|korea|япони|japan|араб|arab|израил|israel|\\busa\\b|америк|britain|великобрит|польш|poland|румын|romania|болгари|сербия|хорвати|греция|туркмен|таджики|киргиз|чехия|czech|словак|венгр|нидерланд|португал|бразил|зарубеж|zarub|швейцар|swiss|австрия|austria|бельги|belgium|дания|denmark|норвеги|norway|швеци|sweden|финлянд|finland|ирланди|ireland|холланди|dutch|хорвати|croatia|словени|slovenia|венгри|hungary|румыни|romania|болгари|bulgaria|сербия|serbia|македон|macedonia|албани|albania|черногори|montenegro|босни|bosnia|косово|kosovo|эстония|estonia|латвия|latvia|литва|lithuania|кипр|cyprus|мальта|malta|люксембург|luxembourg|монако|monaco|андорр|andorra|сан-марино|san marino|ватикан|vatican|лихтенштейн|liechtenstein|исландия|iceland|монгол|mongol', re.I)",
    ),
]
