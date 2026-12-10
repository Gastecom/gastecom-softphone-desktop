#!/usr/bin/env python3
"""
Empaqueta la compilacion de PRODUCCION del softphone de PC en un MSIX para la
Microsoft Store (09/12/2026).

Uso (despues de configurar.bat ON ON + compilar.bat + cmake --install + desplegar.bat):
    py empaquetar-msix.py                 -> MSIX de PRUEBA firmado con linphone.pfx
    py empaquetar-msix.py --store NAME "PUBLISHER" "NOMBRE VISIBLE"
                                          -> MSIX para subir a Partner Center
                                             (sin firmar: la Store lo firma)

Toma C:\\Users\\<usuario>\\gsp\\build\\OUTPUT (lo mismo que empaqueta el NSIS),
genera los logos desde la marca de Gastecom (gastecom_marca.png), rellena msix\\AppxManifest.xml.in y
llama a makeappx (y a signtool en modo prueba).
Salida: distribucion-pc\\MSIX\\Gastecom-Softphone-<version>[-prueba].msix

No incluye openh264.dll: la app lo descarga de Cisco (licencia de Cisco).
"""
import os
import re
import shutil
import subprocess
import sys

from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.environ['USERPROFILE'], 'gsp')
OUTPUT = os.path.join(SRC, 'build', 'OUTPUT')
# Marca circular de Gastecom (la misma que icon.ico, el icono del .exe). OJO: los PNG de
# Linphone/data/icon/hicolor/ son el logo de LINPHONE heredado de upstream, no usarlos.
ICONO = os.path.join(SRC, 'Linphone', 'data', 'image', 'gastecom_marca.png')
PLANTILLA = os.path.join(BASE, 'msix', 'AppxManifest.xml.in')
DESTINO = os.path.join(BASE, 'distribucion-pc', 'MSIX')
STAGING = os.path.join(os.environ['LOCALAPPDATA'], 'gastecom-msix-staging')
SECRETOS = os.path.normpath(os.path.join(BASE, '..', '..', '..', 'secretos', 'Certificado firma PC Softphone'))
KITS = r'C:\Program Files (x86)\Windows Kits\10\bin\10.0.22621.0\x64'

# Identidad de PRUEBA: Publisher = sujeto exacto del certificado propio.
NAME = 'Gastecom.Softphone'
PUBLISHER = 'CN=Gastecom, O=Gastecom, C=ES'
PUBLISHER_DISPLAY = 'Gastecom'


def version_compilada():
    cache = open(os.path.join(SRC, 'build', 'CMakeCache.txt'), encoding='utf-8', errors='replace').read()
    m = re.search(r'^LINPHONEAPP_VERSION:[A-Z]+=(\d+)\.(\d+)\.(\d+)', cache, re.M)
    if not m:
        sys.exit('!! no encuentro LINPHONEAPP_VERSION en build/CMakeCache.txt')
    return '%s.%s.%s.0' % m.groups()   # MSIX: 4 numeros, el ultimo 0 (la Store lo exige)


def logos(dir_assets):
    os.makedirs(dir_assets, exist_ok=True)
    icono = Image.open(ICONO).convert('RGBA')
    for nombre, (w, h) in {'Square44x44Logo': (44, 44), 'Square150x150Logo': (150, 150),
                           'StoreLogo': (50, 50), 'Wide310x150Logo': (310, 150)}.items():
        lienzo = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        lado = min(w, h)
        img = icono.resize((lado, lado), Image.LANCZOS)
        lienzo.paste(img, ((w - lado) // 2, (h - lado) // 2), img)
        lienzo.save(os.path.join(dir_assets, nombre + '.png'))


def main():
    store = len(sys.argv) >= 2 and sys.argv[1] == '--store'
    name, publisher, display = (sys.argv[2:5] if store else (NAME, PUBLISHER, PUBLISHER_DISPLAY))
    exe = os.path.join(OUTPUT, 'bin', 'gastecom-softphone.exe')
    if not os.path.exists(exe):
        sys.exit('!! no existe %s: compila e instala la build de produccion primero' % exe)
    version = version_compilada()

    print('copiando %s -> %s' % (OUTPUT, STAGING))
    shutil.rmtree(STAGING, ignore_errors=True)
    shutil.copytree(OUTPUT, STAGING)
    # Lo que solo servia al instalador NSIS no va en el paquete.
    for sobra in ('gastecom-codesign-public.cer', 'Uninstall.exe'):
        p = os.path.join(STAGING, sobra)
        if os.path.exists(p):
            os.remove(p)
    # OpenH264: el SDK compila su propia openh264.dll en OUTPUT\lib (ENABLE_OPENH264=ON),
    # pero ese binario compilado por nosotros NO se puede repartir: la licencia de patentes
    # solo cubre el binario de Cisco, que la app descarga al arrancar. El instalador NSIS
    # tampoco la lleva (solo el plugin libmsopenh264.dll), asi que aqui se quita igual.
    for raiz, _, ficheros in os.walk(STAGING):
        for f in ficheros:
            if f.lower().startswith('openh264') and f.lower().endswith('.dll'):
                print('quitando %s (OpenH264 se descarga de Cisco)' % os.path.relpath(os.path.join(raiz, f), STAGING))
                os.remove(os.path.join(raiz, f))

    logos(os.path.join(STAGING, 'Assets'))
    manifiesto = open(PLANTILLA, encoding='utf-8').read()
    for k, v in {'@NAME@': name, '@PUBLISHER@': publisher,
                 '@PUBLISHER_DISPLAY@': display, '@VERSION@': version}.items():
        manifiesto = manifiesto.replace(k, v)
    open(os.path.join(STAGING, 'AppxManifest.xml'), 'w', encoding='utf-8').write(manifiesto)

    os.makedirs(DESTINO, exist_ok=True)
    salida = os.path.join(DESTINO, 'Gastecom-Softphone-%s%s.msix' % (version, '' if store else '-prueba'))
    if os.path.exists(salida):
        os.remove(salida)
    subprocess.run([os.path.join(KITS, 'makeappx.exe'), 'pack', '/o', '/d', STAGING, '/p', salida], check=True)

    if not store:
        clave = open(os.path.join(SECRETOS, 'passphrase.txt'), encoding='utf-8').read().strip()
        subprocess.run([os.path.join(KITS, 'signtool.exe'), 'sign', '/fd', 'SHA256',
                        '/f', os.path.join(SECRETOS, 'linphone.pfx'), '/p', clave,
                        '/tr', 'http://timestamp.digicert.com', '/td', 'SHA256', salida],
                       check=True)
    print('\nMSIX: %s' % salida)


if __name__ == '__main__':
    main()
