
!include "MUI2.nsh"

Name "ComputerScanSecurity"
OutFile "installer.exe"
InstallDir "$PROGRAMFILES\ComputerScanSecurity"
RequestExecutionLevel user
Page directory
Page instfiles

Section "MainSection"
    SetOutPath "$INSTDIR"
    File "dist\scan8_copy.exe"
    WriteRegStr HKCU "Software\ComputerScanSecurity" "Install_Dir" "$INSTDIR"
SectionEnd

Section "Uninstall"
    Delete "$INSTDIR\scan6.exe"
    RMDir "$INSTDIR"
    DeleteRegKey HKCU "Software\ComputerScanSecurity"
SectionEnd