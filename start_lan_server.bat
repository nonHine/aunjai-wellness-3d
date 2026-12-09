@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================================================
echo   AunJai Wellness Residence Khon Kaen — Classroom LAN 3D Server (Port 8765)
echo ============================================================================
echo.

for /f "usebackq tokens=*" %%i in (`powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -match 'Wi-Fi|Ethernet' -and $_.IPAddress -notlike '169.254.*' -and $_.IPAddress -ne '127.0.0.1' } | Select-Object -First 1 -ExpandProperty IPAddress)"`) do set LAN_IP=%%i
if "%LAN_IP%"=="" set LAN_IP=10.63.55.219

echo   [คอมพิวเตอร์นำเสนอ]  http://127.0.0.1:8765/aunjai_presentation.html#slide-11
echo   [มือถือ LAN ห้องเรียน] http://%LAN_IP%:8765/aunjai_mobile_3d.html
echo   [เปิดไฟกลางคืนมือถือ]  http://%LAN_IP%:8765/aunjai_mobile_3d.html?mood=night
echo.
echo   * ให้มือถือเชื่อมต่อ Wi-Fi เดียวกัน แล้วกดปุ่ม "QR มือถือ" บนหน้า 11 เพื่อสแกนได้เลย
echo   * หากสแกนไม่ได้ กรุณาอนุญาต Python ผ่าน Windows Firewall (Private Network)
echo ============================================================================
echo.

start "" "http://127.0.0.1:8765/aunjai_presentation.html#slide-11"
python -m http.server 8765 --bind 0.0.0.0
pause
