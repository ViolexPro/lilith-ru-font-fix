$tcl = Join-Path (python -c "import sys; print(sys.base_prefix)") 'tcl'
python -m PyInstaller --clean --noconfirm --onefile --windowed --noupx --collect-submodules fontTools.ttLib.tables --add-data "$tcl/tcl8.6;_tcl_data" --add-data "$tcl/tk8.6;_tk_data" --name Lilith-RU installer.py
