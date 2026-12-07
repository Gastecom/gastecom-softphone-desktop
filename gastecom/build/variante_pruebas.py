# Aplica la variante PRUEBAS (opcion CMake GASTECOM_PRUEBAS) al arbol upstream del softphone de PC.
# Idempotente: si ya esta aplicado, no repite. Respeta los finales de linea CRLF de cada fichero.
import sys, pathlib
U = pathlib.Path(sys.argv[1])

def editar(rel, cambios, marca=None):
    # marca: texto que solo existe si el cambio ya esta aplicado. Si esta, no se toca el fichero.
    # Sin marca, se mira si el texto nuevo ya esta; eso falla si luego se retoca el bloque (07/12/2026:
    # install.cmake se anido dos veces por eso), asi que los bloques que crecen deben llevar marca.
    p = U / rel
    s = p.read_bytes().decode('utf-8')
    if marca and marca in s:
        print('ya aplicado', rel)
        return
    crlf = '\r\n' in s
    s = s.replace('\r\n', '\n')
    for viejo, nuevo in cambios:
        if nuevo.strip() and nuevo in s:
            continue  # ya aplicado
        assert s.count(viejo) == 1, f'{rel}: no encuentro exactamente una vez:\n{viejo}'
        s = s.replace(viejo, nuevo)
    if crlf:
        s = s.replace('\n', '\r\n')
    p.write_bytes(s.encode('utf-8'))
    print('OK', rel)

editar('CMakeLists.txt', [(
'set(LINPHONEAPP_APPLICATION_NAME "Gastecom Softphone" CACHE STRING "Application name" )\n'
'set(LINPHONEAPP_EXECUTABLE_NAME "gastecom-softphone" CACHE STRING "Executable name" )\n',
'# Gastecom (07/12/2026, Izan): variante PRUEBAS, que se instala como "Gastecom Softphone BETA" -nombre\n'
'# elegido por Izan-. Es una app INDEPENDIENTE de la normal que habla con el\n'
'# SBC de pruebas (sbcpruebas.gastecom.es, NUC3). Se compila con -DGASTECOM_PRUEBAS=ON en un directorio\n'
'# de compilacion propio. Cambian el nombre y el ejecutable: con ellos cambian tambien la carpeta de\n'
'# datos (%APPDATA%), la instancia unica (SingleApplication) y la entrada del instalador, asi que las dos\n'
'# apps se instalan y funcionan a la vez sin pisarse. Sin la opcion, todo queda exactamente como antes.\n'
'option(GASTECOM_PRUEBAS "Variante PRUEBAS contra sbcpruebas.gastecom.es" OFF)\n'
'if(GASTECOM_PRUEBAS)\n'
'	set(LINPHONEAPP_APPLICATION_NAME "Gastecom Softphone BETA" CACHE STRING "Application name" )\n'
'	set(LINPHONEAPP_EXECUTABLE_NAME "gastecom-softphone-beta" CACHE STRING "Executable name" )\n'
'else()\n'
'	set(LINPHONEAPP_APPLICATION_NAME "Gastecom Softphone" CACHE STRING "Application name" )\n'
'	set(LINPHONEAPP_EXECUTABLE_NAME "gastecom-softphone" CACHE STRING "Executable name" )\n'
'endif()\n')])

editar('Linphone/application_info.cmake', [(
'set(EXECUTABLE_NAME ${LINPHONEAPP_EXECUTABLE_NAME})\n',
'set(EXECUTABLE_NAME ${LINPHONEAPP_EXECUTABLE_NAME})\n'
'# Gastecom (07/12/2026): SBC al que habla la app. La variante PRUEBAS (ver GASTECOM_PRUEBAS en el\n'
'# CMakeLists.txt raiz) va al SBC de pruebas y lleva su propio identificador.\n'
'if(GASTECOM_PRUEBAS)\n'
'	set(APPLICATION_ID "es.gastecom.softphone.beta")\n'
'	set(GASTECOM_SBC_HOST "sbcpruebas.gastecom.es")\n'
'else()\n'
'	set(GASTECOM_SBC_HOST "sbcsoftphone.gastecom.es")\n'
'endif()\n')])

editar('Linphone/config.h.cmake', [(
'#cmakedefine EXECUTABLE_NAME "${EXECUTABLE_NAME}"\n',
'#cmakedefine EXECUTABLE_NAME "${EXECUTABLE_NAME}"\n'
'// Gastecom (07/12/2026): SBC de la app (sbcsoftphone.gastecom.es, o sbcpruebas en la variante PRUEBAS).\n'
'#cmakedefine GASTECOM_SBC_HOST "${GASTECOM_SBC_HOST}"\n')])

editar('Linphone/model/account/AccountManager.cpp', [
('#include "AccountManager.hpp"\n', '#include "AccountManager.hpp"\n#include "config.h" // GASTECOM_SBC_HOST\n'),
('	static const QString kGastecomSbcDomain = QStringLiteral("sbcsoftphone.gastecom.es");\n'
 '	static const QString kGastecomSbcServer = QStringLiteral("sip:sbcsoftphone.gastecom.es:5091;transport=tls");\n',
 '	// 07/12/2026: el host sale de config.h (GASTECOM_SBC_HOST): sbcsoftphone en la app normal,\n'
 '	// sbcpruebas en la variante PRUEBAS.\n'
 '	static const QString kGastecomSbcDomain = QStringLiteral(GASTECOM_SBC_HOST);\n'
 '	static const QString kGastecomSbcServer = QStringLiteral("sip:" GASTECOM_SBC_HOST ":5091;transport=tls");\n')])

editar('Linphone/model/core/CoreModel.cpp', [
('#include "CoreModel.hpp"\n', '#include "CoreModel.hpp"\n#include "config.h" // GASTECOM_SBC_HOST\n'),
('static const QStringList kDominiosProvisioningPermitidos = {QStringLiteral("sbcsoftphone.gastecom.es")};\n',
 '// 07/12/2026: se anade el SBC de la propia app (GASTECOM_SBC_HOST). En la app normal es el mismo\n'
 '// sbcsoftphone (la lista no cambia). En la variante PRUEBAS anade sbcpruebas.gastecom.es; sbcsoftphone\n'
 '// se mantiene porque el portal de pruebas publica sus enlaces como sbcsoftphone.gastecom.es/pruebas/...\n'
 'static const QStringList kDominiosProvisioningPermitidos = {QStringLiteral("sbcsoftphone.gastecom.es"),\n'
 '                                                           QStringLiteral(GASTECOM_SBC_HOST)};\n'),
('	QString domain = "sbcsoftphone.gastecom.es";\n', '	QString domain = GASTECOM_SBC_HOST;\n')])

editar('cmake/install/install.cmake', [(
'install(FILES "${CMAKE_SOURCE_DIR}/Linphone/data/config/linphonerc-factory" DESTINATION "${CMAKE_INSTALL_DATAROOTDIR}/${EXECUTABLE_NAME}")\n',
'# Gastecom (07/12/2026): en la variante PRUEBAS el factory se instala apuntando al SBC de pruebas\n'
'# (mismo fichero, cambiando sbcsoftphone.gastecom.es por GASTECOM_SBC_HOST). La app normal instala el\n'
'# fichero tal cual.\n'
'if(GASTECOM_PRUEBAS)\n'
'	file(READ "${CMAKE_SOURCE_DIR}/Linphone/data/config/linphonerc-factory" GASTECOM_FACTORY)\n'
'	string(REPLACE "sbcsoftphone.gastecom.es" "${GASTECOM_SBC_HOST}" GASTECOM_FACTORY "${GASTECOM_FACTORY}")\n'
# 07/12/2026, Izan: en la BETA fuera el boton "Cuenta SIP de terceros" de la pantalla de conexion
# ("Registrarse" ya lo quita el factory comun desde el 07/12, igual que Mac e iOS).
'	# Izan (07/12/2026): en la BETA, sin "Cuenta SIP de terceros" en la pantalla de conexion -"Registrarse"\n'
'	# ya lo quita el factory comun-. Solo queda el aprovisionamiento remoto.\n'
'	string(REPLACE "[ui]\\n" "[ui]\\nassistant_hide_third_party_account=1\\n" GASTECOM_FACTORY "${GASTECOM_FACTORY}")\n'
'	file(WRITE "${CMAKE_BINARY_DIR}/gastecom-pruebas/linphonerc-factory" "${GASTECOM_FACTORY}")\n'
'	install(FILES "${CMAKE_BINARY_DIR}/gastecom-pruebas/linphonerc-factory" DESTINATION "${CMAKE_INSTALL_DATAROOTDIR}/${EXECUTABLE_NAME}")\n'
'else()\n'
'	install(FILES "${CMAKE_SOURCE_DIR}/Linphone/data/config/linphonerc-factory" DESTINATION "${CMAKE_INSTALL_DATAROOTDIR}/${EXECUTABLE_NAME}")\n'
'endif()\n')], marca='if(GASTECOM_PRUEBAS)')

# 07/12/2026: la BETA no se queda con tel: ni callto: (ver el comentario dentro del .nsi). Se aplica
# con un script aparte porque las rutas del .nsi llevan barras invertidas.
import runpy; runpy.run_path(str(pathlib.Path(__file__).with_name('variante_pruebas_nsi.py')), run_name='__main__')
