#!/usr/bin/env python3
"""Script automatizado para compilar la aplicación a .exe."""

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


def build_exe_simple():
    """Crear build simple con PyInstaller."""
    
    print("🔧 Creando ejecutable...")
    
    # Verificar que los archivos existen
    if not Path('src/main.py').exists():
        print("❌ Error: No se encontró src/main.py")
        return False
    
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--name', 'LiveSubtitleTranslator',
        '--hidden-import', 'PySide6.QtCore',
        '--hidden-import', 'PySide6.QtWidgets',
        '--hidden-import', 'PySide6.QtGui',
        '--hidden-import', 'faster_whisper',
        '--hidden-import', 'sounddevice',
        '--hidden-import', 'numpy',
        '--hidden-import', 'torch',
        '--collect-all', 'faster_whisper',
        '--collect-all', 'torch',
        'src/main.py'
    ]
    
    print(f"Ejecutando PyInstaller...")
    print("⚠️  Este proceso puede tomar varios minutos...")
    
    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=False,  # Mostrar output en tiempo real
            text=True
        )
        
        print("✅ Compilación exitosa!")
        return True
        
    except subprocess.CalledProcessError as e:
        print("❌ Error durante la compilación")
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
        # Mostrar contenido de dist/ para debug
        dist_path = Path('dist')
        if dist_path.exists():
            print("Contenido de dist/:")
            for item in dist_path.iterdir():
                print(f"  - {item.name}")
        return False


def main():
    """Función principal del build automatizado."""
    
    print("🚀 Live Subtitle Translator - AUTO BUILD")
    print("=" * 50)
    
    # Verificar que estamos en el directorio correcto
    if not Path('src/main.py').exists():
        print("❌ Error: No se encontró src/main.py")
        print("   Ejecuta este script desde el directorio raíz del proyecto")
        sys.exit(1)
    
    # Limpiar builds anteriores
    clean_build_dirs()
    
    # Build automático
    print("🔧 Iniciando build automático...")
    success = build_exe_simple()
    
    if success:
        if verify_build():
            print("\n🎉 ¡Build completado exitosamente!")
            print("\n📁 Archivos generados:")
            print("   dist/LiveSubtitleTranslator.exe - Ejecutable principal")
            print("\n🔧 Para distribuir:")
            print("   Copia dist/LiveSubtitleTranslator.exe al equipo destino")
            print("\n⚠️  Requerimientos del sistema destino:")
            print("   - Windows 10/11")
            print("   - Micrófono conectado")
            print("   - Visual C++ Redistributable")
            print("   - Drivers de audio actualizados")
        else:
            print("\n❌ Build falló - revisar errores arriba")
            sys.exit(1)
    else:
        print("\n❌ Error durante el build")
        sys.exit(1)


if __name__ == "__main__":
    main()