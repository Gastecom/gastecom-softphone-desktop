# Gastecom Softphone para PC (Windows)

Fork de [linphone-desktop](https://github.com/BelledonneCommunications/linphone-desktop),
distribuido bajo GPLv3 (ver `LICENSE.txt`).

- `gastecom/sdk/`: cambios propios sobre el SDK de Linphone (`external/linphone-sdk`,
  rama 5.5): secretos fuera del log en belle-sip y liblinphone, y nombre de los
  contactos LDAP. Se aplican con `git am` dentro de `external/linphone-sdk`.
- `gastecom/build/`: scripts con los que se compila el instalador (`configurar.bat`,
  `compilar.bat`, `desplegar.bat`...). La firma del instalador usa un certificado
  que no forma parte de este repositorio.

## Compilar

```bat
configurar.bat OFF ON            :: VPX, instalador NSIS
compilar.bat 3
cd <carpeta de compilacion> && cmake --install .
```

## Variante BETA (pruebas internas)

`configurar.bat OFF ON PRUEBAS` + `compilar.bat 3 PRUEBAS` compila **Gastecom Softphone BETA**
(`-DGASTECOM_PRUEBAS=ON`): una app independiente que se conecta al SBC de pruebas
(`sbcpruebas.gastecom.es`), con su propio ejecutable, carpeta de datos e instalador, así que
se instala junto a la normal. No registra `tel:`/`callto:` (siguen abriendo la app normal) y
no muestra «Cuenta SIP de terceros». Se compila en la carpeta `beta`: con un nombre más largo,
openh264 pasa el límite de 260 caracteres de ruta de Windows.

## App de Mac

La versión para macOS vive en su propio repositorio, `Gastecom/gastecom-softphone-mac`: es
este mismo código más los cambios de compilación de macOS. Los arreglos del código común se
hacen aquí y se llevan también allí.
