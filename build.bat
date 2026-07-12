@echo off
echo Building BlenderCollectionExporter addon...

set "OUT_DIR=Release"
set "ZIP_NAME=BlenderCollectionExporter.zip"
set "ZIP_PATH=%OUT_DIR%\%ZIP_NAME%"
set "TEMP_DIR=%OUT_DIR%\BlenderCollectionExporter"

if not exist "%OUT_DIR%" (
    mkdir "%OUT_DIR%"
)

if exist "%ZIP_PATH%" (
    del "%ZIP_PATH%"
)

if exist "%TEMP_DIR%" (
    rmdir /s /q "%TEMP_DIR%"
)
mkdir "%TEMP_DIR%"

echo Copying files...
xcopy /E /I /Y "src\*" "%TEMP_DIR%" > nul

echo Compressing directory into %ZIP_PATH%...
powershell -Command "Compress-Archive -Path '%TEMP_DIR%' -DestinationPath '%ZIP_PATH%' -Force"

echo Cleaning up...
rmdir /s /q "%TEMP_DIR%"

echo.
echo Build completed successfully!
echo Please install %ZIP_PATH% from Blender Preferences.
pause
