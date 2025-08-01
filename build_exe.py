#!/usr/bin/env python3
"""Script para compilar la aplicación a .exe usando PyInstaller."""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def clean_build_dirs():
    """Limpiar directorios de build anteriores."""
    dirs_to_clean = ['build', 'dist', '__pycache__']
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            print(f"🧹 Limpiando directorio: {dir_name}")
            shutil.rmtree(dir_name)
    
    # Limpiar archivos .spec
    for spec_file in Path('.').glob('*.spec'):
        print(f"🧹 Eliminando: {spec_file}")
        spec_file.unlink()


def create_pyinstaller_spec():
    """Crear archivo .spec personalizado para PyInstaller."""
    
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

# Configuración del build
block_cipher = None
app_name = "LiveSubtitleTranslator"

# Análisis de dependencias
a = Analysis(
    ['src/main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Incluir modelos de transformers/tokenizers si es necesario
        # ('models', 'models'),
    ],
    hiddenimports=[
        # Imports específicos que PyInstaller podría no detectar
        'faster_whisper',
        'torch',
        'numpy',
        'sounddevice',
        'PySide6.QtCore',
        'PySide6.QtWidgets', 
        'PySide6.QtGui',
        'transformers',
        'tokenizers',
        'ctranslate2',
        'av',
        # Específicos de faster-whisper
        'faster_whisper.transcribe',
        'faster_whisper.vad',
        'faster_whisper.audio',
        # Específicos de sounddevice
        '_sounddevice',
        'sounddevice._internal',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Excluir módulos no necesarios para reducir tamaño
        'matplotlib',
        'IPython',
        'jupyter',
        'notebook',
        'pandas',
        'scipy',
        'sklearn',
        'PIL.ImageTk',  # Mantener PIL core pero no Tk
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Configuración del PYZ
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Configuración del ejecutable
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name=app_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No mostrar consola en Windows
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Añadir icon='icon.ico' si tienes un icono
)
'''
    
    with open('build_app.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ Archivo .spec creado: build_app.spec")


def run_pyinstaller():
    """Ejecutar PyInstaller con la configuración personalizada."""
    
    print("🔧 Iniciando compilación con PyInstaller...")
    print("⚠️  Este proceso puede tomar varios minutos...")
    
    # Comando PyInstaller
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--clean',
        'build_app.spec'
    ]
    
    print(f"Ejecutando: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True
        )
        
        print("✅ Compilación exitosa!")
        print(result.stdout)
        
        return True
        
    except subprocess.CalledProcessError as e:
        print("❌ Error durante la compilación:")
        print(e.stdout)
        print(e.stderr)
        return False


def create_simple_build():
    """Crear build simple sin .spec personalizado."""
    
    print("🔧 Creando build simple...")
    
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--windowed',
        '--name', 'LiveSubtitleTranslator',
        '--add-data', 'src;src',
        'src/main.py'
    ]
    
    print(f"Ejecutando: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True
        )
        
        print("✅ Build simple exitoso!")
        return True
        
    except subprocess.CalledProcessError as e:
        print("❌ Error durante build simple:")
        print(e.stdout)
        print(e.stderr)
        return False


def verify_build():
    """Verificar que el ejecutable se creó correctamente."""
    
    exe_path = Path('dist/LiveSubtitleTranslator.exe')
    
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"✅ Ejecutable creado: {exe_path}")
        print(f"📏 Tamaño: {size_mb:.1f} MB")
        return True
    else:
        print("❌ No se encontró el ejecutable en dist/")
        return False


def main():
    """Función principal del script de build."""
    
    print("🚀 Live Subtitle Translator - Build Script")
    print("=" * 50)
    
    # Verificar que estamos en el directorio correcto
    if not Path('src/main.py').exists():
        print("❌ Error: No se encontró src/main.py")
        print("   Ejecuta este script desde el directorio raíz del proyecto")
        sys.exit(1)
    
    # Limpiar builds anteriores
    clean_build_dirs()
    
    # Opción de build
    print("\nOpciones de build:")
    print("1. Build personalizado (recomendado)")
    print("2. Build simple") 
    print("3. Solo crear .spec file")
    
    choice = input("\nSelecciona opción (1-3) [1]: ").strip() or "1"
    
    if choice == "3":
        create_pyinstaller_spec()
        print("\n✅ Archivo .spec creado. Puedes editarlo y luego ejecutar:")
        print("   uv run pyinstaller build_app.spec")
        return
    
    elif choice == "2":
        success = create_simple_build()
    
    else:  # choice == "1"
        create_pyinstaller_spec()
        success = run_pyinstaller()
    
    if success:
        if verify_build():
            print("\n🎉 ¡Build completado exitosamente!")
            print("\n📁 Archivos generados:")
            print("   dist/LiveSubtitleTranslator.exe - Ejecutable principal")
            print("\n🔧 Para probar:")
            print("   cd dist")
            print("   ./LiveSubtitleTranslator.exe")
            print("\n⚠️  Nota: El ejecutable necesita:")
            print("   - Micrófono conectado")
            print("   - Drivers de audio instalados")
            print("   - Visual C++ Redistributable (Windows)")
        else:
            print("\n❌ Build falló - revisar errores arriba")
            sys.exit(1)
    else:
        print("\n❌ Error durante el build")
        sys.exit(1)


if __name__ == "__main__":
    main()