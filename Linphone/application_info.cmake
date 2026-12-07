set(APPLICATION_DESCRIPTION "Softphone corporativo de Gastecom")
set(APPLICATION_ID "es.gastecom.softphone")
set(APPLICATION_NAME ${LINPHONEAPP_APPLICATION_NAME})
set(APPLICATION_URL "https://www.gastecom.es")
set(APPLICATION_VENDOR "Gastecom")
set(APPLICATION_LICENCE "GNU General Public License V3")
set(APPLICATION_LICENCE_URL "https://www.gnu.org/licenses/gpl-3.0.html")
set(APPLICATION_START_LICENCE "2010")
set(APPLICATION_SEMVER ${LINPHONEAPP_VERSION})

set(EXECUTABLE_NAME ${LINPHONEAPP_EXECUTABLE_NAME})
# Gastecom (07/12/2026): SBC al que habla la app. La variante PRUEBAS (ver GASTECOM_PRUEBAS en el
# CMakeLists.txt raiz) va al SBC de pruebas y lleva su propio identificador.
if(GASTECOM_PRUEBAS)
	set(APPLICATION_ID "es.gastecom.softphone.beta")
	set(GASTECOM_SBC_HOST "sbcpruebas.gastecom.es")
else()
	set(GASTECOM_SBC_HOST "sbcsoftphone.gastecom.es")
endif()
