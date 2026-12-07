#!/usr/bin/env python3
"""
Patch: external/linphone-sdk/liblinphone/src/ldap/ldap-contact-provider.cpp

Bug de Belledonne: Friend::create(core, address) trata el 2o argumento como
URI SIP. En la busqueda LDAP ahi llega el nombre del contacto (p.ej.
"ELIZALDE JESUS"), que nunca es una URI valida -> el parseo de direccion
fallaba y el contacto se guardaba con el nombre vacio, pese a que la
conexion LDAP (bind, busqueda, TLS) funcionaba bien. Las direcciones ya se
anaden despues con addAddress(), asi que no hace falta pasarle nada al
constructor.

Vive fuera del submodulo (Desktop/patches/) para que el fix sea visible en
`git diff` de este repo y sobreviva a un `git submodule update` de
external/linphone-sdk. Idempotente: si ya esta aplicado, no hace nada.
configurar.bat ya llama a apply_all.py, que llama a este script - no hace
falta ejecutarlo a mano salvo para depurar.
"""
import os
import re
import sys

PATCHES_DIR = os.path.dirname(os.path.abspath(__file__))
DESKTOP_DIR = os.path.dirname(PATCHES_DIR)
TARGET = os.path.join(
    DESKTOP_DIR, "upstream", "external", "linphone-sdk", "liblinphone",
    "src", "ldap", "ldap-contact-provider.cpp",
)

MARKER = "Gastecom fix (2026-08-19)"

OLD_PATTERN = re.compile(
    r"([ \t]*)std::shared_ptr<Friend> lFriend = "
    r"Friend::create\(mCore, ldapData\.mName\.first\);[ \t]*\n"
    r"([ \t]*)for \(auto sipAddress : ldapData\.mSip\) \{"
)

NEW_TEMPLATE = (
    "{indent}// Gastecom fix (2026-08-19): Friend::create(core, address) intenta parsear\n"
    "{indent}// el 2o argumento como URI SIP. Aqui llegaba el nombre (p.ej. \"ELIZALDE\n"
    "{indent}// JESUS\"), que nunca es una URI valida -> \"bad uri\" y el contacto se\n"
    "{indent}// quedaba con el nombre vacio. Las direcciones ya se anaden abajo con\n"
    "{indent}// addAddress(), asi que no hace falta pasar nada al constructor.\n"
    "{indent}std::shared_ptr<Friend> lFriend = Friend::create(mCore);\n"
    "{indent}lFriend->setName(ldapData.mName.first);\n"
    "{indent2}for (auto sipAddress : ldapData.mSip) {{"
)


def main():
    if not os.path.exists(TARGET):
        print(f"ERROR: no existe {TARGET}")
        print("El submodulo external/linphone-sdk no esta inicializado.")
        print("Ejecuta: git submodule update --init external/linphone-sdk")
        print("(clon completo, sin --depth - el commit fijado no es punta de rama,")
        print("ver Desktop/CLAUDE.md).")
        return 1

    with open(TARGET, "r", encoding="utf-8") as f:
        content = f.read()

    if MARKER in content:
        print(f"OK: parche ya aplicado ({os.path.relpath(TARGET, DESKTOP_DIR)})")
        return 0

    match = OLD_PATTERN.search(content)
    if not match:
        print(f"ERROR: no se encontro el patron esperado en {TARGET}")
        print("El fichero probablemente cambio en una actualizacion del SDK de Belledonne.")
        print("Revisar a mano el bug de nombre vacio en contactos LDAP: Friend::create(core,")
        print("address) parsea el 2o argumento como URI SIP en vez de como nombre. Una vez")
        print("localizado el nuevo patron, actualizar OLD_PATTERN en este script.")
        return 1

    indent, indent2 = match.group(1), match.group(2)
    replacement = NEW_TEMPLATE.format(indent=indent, indent2=indent2)
    patched = content[: match.start()] + replacement + content[match.end():]

    with open(TARGET, "w", encoding="utf-8") as f:
        f.write(patched)

    print(f"OK: parche aplicado ({os.path.relpath(TARGET, DESKTOP_DIR)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
