#!/usr/bin/env python3
"""
Aplica todos los parches Gastecom sobre external/linphone-sdk (submodulo
vendorizado del cliente de PC).

Uso:  py patches\\apply_all.py        (Windows)
      python3 patches/apply_all.py    (resto)

Cada parche es idempotente: si ya esta aplicado, no hace nada y termina en
0. configurar.bat llama a este script automaticamente antes de invocar a
CMake - no hace falta ejecutarlo a mano en el flujo normal, solo tras un
`git submodule update` manual o para depurar un parche suelto.
"""
import importlib.util
import os
import sys

PATCHES_DIR = os.path.dirname(os.path.abspath(__file__))

PATCH_FILES = [
    "ldap-contact-provider.patch.py",
]


def run_patch(filename):
    path = os.path.join(PATCHES_DIR, filename)
    spec = importlib.util.spec_from_file_location(filename, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main()


def main():
    print("=== Gastecom PC: parches sobre external/linphone-sdk ===")
    failures = 0
    for filename in PATCH_FILES:
        print(f"\n-- {filename} --")
        try:
            rc = run_patch(filename)
        except Exception as exc:
            print(f"ERROR ejecutando {filename}: {exc}")
            rc = 1
        if rc != 0:
            failures += 1
    print()
    if failures:
        print(f"FALLARON {failures} parche(s). Revisar arriba antes de compilar.")
        return 1
    print("Todos los parches OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
