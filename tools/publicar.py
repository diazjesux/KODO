#!/usr/bin/env python3
"""Arma el repositorio de Kodi: zips/<id>/<id>-<versión>.zip, addons.xml y addons.xml.md5.
Uso: python3 tools/publicar.py <carpeta del addon> [<otra carpeta> ...]"""
import os, re, sys, hashlib, zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIPS = os.path.join(RAIZ, 'zips')
SALTAR = ('__pycache__', '.git', '.DS_Store')


def info(carpeta):
    xml = open(os.path.join(carpeta, 'addon.xml'), encoding='utf-8').read()
    m = re.search(r'<addon\b[^>]*\bid="([^"]+)"[^>]*\bversion="([^"]+)"', xml, re.S)
    return m.group(1), m.group(2), xml


def empacar(carpeta):
    aid, ver, _ = info(carpeta)
    destino = os.path.join(ZIPS, aid)
    os.makedirs(destino, exist_ok=True)
    zpath = os.path.join(destino, '%s-%s.zip' % (aid, ver))
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(carpeta):
            dirs[:] = [d for d in dirs if d not in SALTAR]
            for f in files:
                if f in SALTAR or f.endswith('.pyc'):
                    continue
                full = os.path.join(base, f)
                z.write(full, os.path.join(aid, os.path.relpath(full, carpeta)))
    # deja solo las 2 versiones más nuevas
    viejos = sorted((f for f in os.listdir(destino) if f.endswith('.zip')),
                    key=lambda f: [int(x) if x.isdigit() else x for x in re.split(r'[.-]', f)])
    for f in viejos[:-2]:
        os.remove(os.path.join(destino, f))
    for extra in ('icon.png', 'fanart.jpg'):
        src = os.path.join(carpeta, extra)
        if os.path.exists(src):
            with open(src, 'rb') as a, open(os.path.join(destino, extra), 'wb') as b:
                b.write(a.read())
    return aid, ver


def indice():
    partes = []
    for aid in sorted(os.listdir(ZIPS)):
        zs = sorted((f for f in os.listdir(os.path.join(ZIPS, aid)) if f.endswith('.zip')),
                    key=lambda f: [int(x) if x.isdigit() else x for x in re.split(r'[.-]', f)])
        if not zs:
            continue
        with zipfile.ZipFile(os.path.join(ZIPS, aid, zs[-1])) as z:
            xml = z.read('%s/addon.xml' % aid).decode('utf-8')
        xml = re.sub(r'<\?xml[^>]*\?>', '', xml).strip()
        partes.append(xml)
    todo = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n' + '\n'.join(partes) + '\n</addons>\n'
    open(os.path.join(RAIZ, 'addons.xml'), 'w', encoding='utf-8').write(todo)
    md5 = hashlib.md5(todo.encode('utf-8')).hexdigest()
    open(os.path.join(RAIZ, 'addons.xml.md5'), 'w').write(md5)


if __name__ == '__main__':
    for c in sys.argv[1:]:
        print('%s %s' % empacar(c))
    indice()
    print('addons.xml listo')
