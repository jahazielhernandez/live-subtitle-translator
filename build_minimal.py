#!/usr/bin/env python3
"""Build minimal sin torch completo para prueba rápida."""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def build_minimal():
    """Build mínimo para testing rápido."""
    
    print("🚀 Creando build mínimo para testing...")
    
    # Limpiar
    if Path('dist').exists():
        shutil.rmtree('dist')
    if Path('build').exists():
        shutil.rmtree('build')
    
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--name', 'SubtitleTranslator',
        '--windowed',
        # Solo includes mínimos necesarios
        '--hidden-import', 'PySide6.QtCore',
        '--hidden-import', 'PySide6.QtWidgets', 
        '--hidden-import', 'PySide6.QtGui',
        # Excluir torch y componentes pesados
        '--exclude-module', 'torch',
        '--exclude-module', 'transformers',
        '--exclude-module', 'faster_whisper',
        '--exclude-module', 'numpy',
        'src/main.py'
    ]
    
    print("Ejecutando PyInstaller (build mínimo)...")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Build mínimo completado!")
        
        # Verificar resultado
        exe_path = Path('dist/SubtitleTranslator.exe')
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"📁 Ejecutable: {exe_path} ({size_mb:.1f} MB)")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print("❌ Error en build mínimo:")
        print(e.stdout)
        print(e.stderr)
        return False


if __name__ == "__main__":
    build_minimal()