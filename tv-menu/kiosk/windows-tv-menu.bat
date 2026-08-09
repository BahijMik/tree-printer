@echo off
REM ===========================================================================
REM  تشغيل منيو التلفزيون بوضع Kiosk  —  بدون شريط عنوان وبدون تبويبات
REM  Launch the TV menu in kiosk mode - no URL bar, no tabs, no edges
REM ---------------------------------------------------------------------------
REM  طريقة الاستخدام:
REM   1) دبل كليك على هذا الملف للتجربة.
REM   2) للتشغيل التلقائي مع الجهاز:
REM      Win + R  ->  shell:startup  ->  انسخ اختصار هذا الملف داخل المجلد.
REM   3) للخروج من وضع Kiosk:  Alt + F4
REM ===========================================================================

set "URL=https://alshelhgroup.com/tv"

REM ابحث عن Chrome ثم Edge
set "BROWSER="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe"      set "BROWSER=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "BROWSER=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if not defined BROWSER if exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" set "BROWSER=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"

if not defined BROWSER (
  echo.
  echo   لم يتم العثور على Chrome او Edge.
  echo   Chrome / Edge not found. Install Chrome and run again.
  echo.
  pause
  exit /b 1
)

REM ملف تعريف منفصل حتى لا تظهر رسائل "استعادة الصفحات" او تسجيل الدخول
set "PROFILE=%LOCALAPPDATA%\TvMenuKiosk"

start "" "%BROWSER%" ^
  --kiosk ^
  --start-fullscreen ^
  --user-data-dir="%PROFILE%" ^
  --noerrdialogs ^
  --disable-infobars ^
  --disable-session-crashed-bubble ^
  --disable-features=TranslateUI,InfiniteSessionRestore ^
  --no-first-run ^
  --disable-pinch ^
  --overscroll-history-navigation=0 ^
  --check-for-update-interval=31536000 ^
  --autoplay-policy=no-user-gesture-required ^
  "%URL%"
