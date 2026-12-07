# Parte .nsi de variante_pruebas.py (07/12/2026): la app BETA no registra tel: ni callto:. Idempotente.
import pathlib
import sys
p=pathlib.Path(sys.argv[1])/"cmake/install/windows/install.nsi.in"; s=p.read_bytes().decode('utf-8'); crlf='\r\n' in s; s=s.replace('\r\n','\n')
a='WriteRegStr HKCR "tel" "" "URL:tel Protocol"\n'
fin=r'WriteRegStr HKCR "callto\Shell\Open\Command" "" "$\"$INSTDIR\bin\@EXECUTABLE_NAME@.exe$\" $\"%1$\""'+'\n'
if '!if "@GASTECOM_PRUEBAS@"' not in s:
    assert s.count(a)==1 and s.count(fin)==1
    s=s.replace(a,'; Gastecom (07/12/2026): la app BETA -variante GASTECOM_PRUEBAS, contra el SBC de pruebas- NO se\n'
      '; queda con tel: ni callto:. Se instala a la vez que la de produccion y, si los registrara, el\n'
      '; click to call de Outlook o del navegador abriria la BETA. Solo los registra la app normal.\n'
      '!if "@GASTECOM_PRUEBAS@" != "ON"\n'+a)
    s=s.replace(fin,fin+'!endif\n')
if crlf: s=s.replace('\n','\r\n')
p.write_bytes(s.encode('utf-8')); print('OK')
