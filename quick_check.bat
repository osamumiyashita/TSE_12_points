@echo off
echo ============================================
echo QUICK SYSTEM CHECK FOR LLM
echo ============================================
echo.
echo CPU INFO:
wmic cpu get name, numberofcores, numberoflogicalprocessors
echo.
echo MEMORY INFO:
wmic memorychip get capacity
echo.
echo GPU INFO:
wmic path win32_VideoController get name, AdapterRAM
echo.
echo AVAILABLE DISK SPACE:
wmic logicaldisk get size,freespace,caption
echo.
pause