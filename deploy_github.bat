@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================================================
echo   AunJai Wellness Residence Khon Kaen — GitHub Pages Deploy Helper
echo ============================================================================
echo.

where git >nul 2>nul
if errorlevel 1 (
  echo [ERROR] ไม่พบ Git ในเครื่อง กรุณาติดตั้ง Git for Windows ก่อนใช้งาน
  pause
  exit /b 1
)

if not exist ".git" (
  git init -b main
)

git status -s
echo.
set /p REPO_URL="วางลิงก์ GitHub Repository (เช่น https://github.com/USERNAME/aunjai-wellness-3d.git): "
if "%REPO_URL%"=="" (
  echo [CANCELLED] ไม่ได้ระบุ URL ของ GitHub Repository
  pause
  exit /b 1
)

git remote remove origin >nul 2>nul
git remote add origin "%REPO_URL%"
git add .
git commit -m "Deploy AunJai Wellness 3D Mobile & Presentation" >nul 2>nul
git branch -M main

echo.
echo กำลังส่งโค้ดขึ้น GitHub (main)...
git push -u origin main
if errorlevel 1 (
  echo.
  echo [ERROR] Push ไม่สำเร็จ กรุณาตรวจสอบสิทธิ์ล็อกอิน GitHub หรือ URL ของ Repository
  pause
  exit /b 1
)

echo.
echo ============================================================================
echo   ส่งขึ้น GitHub สำเร็จแล้ว!
echo   ขั้นตอนต่อไปบนเว็บ GitHub:
echo     1. ไปที่ Settings ^> Pages ^> Source เลือก "GitHub Actions"
echo     2. รอประมาณ 30-60 วินาที แล้วคัดลอกลิงก์ https://USERNAME.github.io/REPO/
echo     3. นำลิงก์ไปวางในปุ่ม "QR มือถือ" บนสไลด์หน้า 11 ได้ทันที!
echo ============================================================================
pause
