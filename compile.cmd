@echo off
setlocal
cd /d "%~dp0"
if /i "%VSCMD_ARG_TGT_ARCH%"=="x64" goto ready
set "FINDVS=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%FINDVS%" goto failed
for /f "usebackq tokens=*" %%i in (`"%FINDVS%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "DEVTOOLS=%%i\Common7\Tools\VsDevCmd.bat"
if not exist "%DEVTOOLS%" goto failed
call "%DEVTOOLS%" -arch=x64 -host_arch=x64
if errorlevel 1 exit /b 1
:ready
if not defined REBRICKED_JOBS set REBRICKED_JOBS=8
if /i "%~1"=="configure" goto configure
if exist release\build.ninja goto build
:configure
cmake -S isle-portable -B release -G Ninja -DCMAKE_BUILD_TYPE=Release -DISLE_BUILD_CONFIG=OFF -DISLE_USE_LWS=OFF -DISLE_BUILD_ASSETS=OFF -DISLE_COMPILE_SHADERS=OFF -DFETCHCONTENT_SOURCE_DIR_SDL3="%CD%/SDL" -DFETCHCONTENT_SOURCE_DIR_INIPARSER="%CD%/iniparser" -DFETCHCONTENT_SOURCE_DIR_MINIAUDIO="%CD%/isle-portable/3rdparty/miniaudio" -DFETCHCONTENT_SOURCE_DIR_LIBSMACKER="%CD%/isle-portable/3rdparty/libsmacker" >generate.log 2>&1
if errorlevel 1 (type generate.log & exit /b 1)
:build
cmake --build release --target isle -j %REBRICKED_JOBS% >compile.log 2>&1
if errorlevel 1 (type compile.log & exit /b 1)
echo RE-BRICKED engine compiled in release\
exit /b 0
:failed
echo Install Visual Studio with Desktop development with C++ and the Windows SDK or open an x64 Native Tools command prompt.
exit /b 1
