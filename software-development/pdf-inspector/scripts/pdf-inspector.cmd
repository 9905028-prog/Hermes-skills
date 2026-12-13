@echo off
set BIN_DIR=%USERPROFILE%\.cargo\bin
set "BIN_DIR=%USERPROFILE%\.cargo\bin"

if "%1"=="doctor" (
    echo {^"pdf2md": "%BIN_DIR%\pdf2md.exe", ^"detect-pdf": "%BIN_DIR%\detect-pdf.exe", ^"dump_ops": "%BIN_DIR%\dump_ops.exe"}
    for %%f in (detect-pdf.exe dump_ops.exe pdf2md.exe) do (
        if exist "%BIN_DIR%\%%f" (
            echo [OK] %%f
        ) else (
            echo [MISSING] %%f
        )
    )
    exit /b 0
)

if "%1"=="detect-summary" (
    if "%2"=="" (
        echo ERROR: Usage: pdf-inspector detect-summary ^<pdf_file^>
        exit /b 1
    )
    for /f "delim=" %%i in ('%BIN_DIR%\detect-pdf.exe "%2" --json') do (
        set JSON=%%i
    )
    set "JSON=%JSON:"=^"%
    echo %JSON%
    exit /b 0
)

if "%1"=="pdf2md" (
    if "%2"=="" (
        echo ERROR: Usage: pdf-inspector pdf2md ^<pdf_file^> [output_file]
        exit /b 1
    )
    %BIN_DIR%\pdf2md.exe %*
    exit /b %ERRORLEVEL%
)

if "%1"=="detect-pdf" (
    if "%2"=="" (
        echo ERROR: Usage: pdf-inspector detect-pdf ^<pdf_file^> [--json]
        exit /b 1
    )
    %BIN_DIR%\detect-pdf.exe %*
    exit /b %ERRORLEVEL%
)

if "%1"=="dump-ops" (
    if "%2"=="" (
        echo ERROR: Usage: pdf-inspector dump-ops ^<pdf_file^>
        exit /b 1
    )
    %BIN_DIR%\dump_ops.exe %*
    exit /b %ERRORLEVEL%
)

echo pdf-inspector 0.1.7
echo Usage: pdf-inspector ^<subcommand^> [args]
echo Subcommands: doctor, detect-summary, pdf2md, detect-pdf, dump-ops