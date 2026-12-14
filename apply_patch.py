#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Применяет патч к iptv_tools.py.
Использование: python3 apply_patch.py patch_001.py
Файл патча должен содержать список REPLACEMENTS = [(old, new), ...]
или REGEX_PATCHES = [(pattern, replacement), ...].
"""
import sys, os, re, importlib.util

TARGET = os.path.join(os.path.dirname(__file__), 'iptv_tools.py')

def load_module(path):
    spec = importlib.util.spec_from_file_location('patch', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def main(patch_file):
    p = load_module(patch_file)
    with open(TARGET, encoding='utf-8') as f:
        src = f.read()
    original = src
    applied, skipped = [], []

    # строковые замены
    for old, new in getattr(p, 'REPLACEMENTS', []):
        if old not in src:
            skipped.append(('replace', old[:80]))
            continue
        src = src.replace(old, new, 1)
        applied.append(('replace', old[:60]))

    # регулярки (pattern -> replacement)
    for pattern, repl in getattr(p, 'REGEX_PATCHES', []):
        rx = re.compile(pattern, re.S) if getattr(p, 'DOTALL', False) else re.compile(pattern)
        if not rx.search(src):
            skipped.append(('regex', pattern[:60]))
            continue
        src, n = rx.subn(repl, src, count=1)
        if n:
            applied.append(('regex', pattern[:60]))

    if src == original:
        print('НИЧЕГО НЕ ИЗМЕНИЛОСЬ (патч уже применён или не найден)')
        return
    with open(TARGET, 'w', encoding='utf-8') as f:
        f.write(src)
    print('ПРИМЕНЕНО (%d):' % len(applied))
    for k, v in applied: print('  +', k, '|', v)
    if skipped:
        print('ПРОПУЩЕНО (%d):' % len(skipped))
        for k, v in skipped: print('  -', k, '|', v)
    print('ГОТОВО. Сохрани:', TARGET)

if __name__ == '__main__':
    main(sys.argv[1])
