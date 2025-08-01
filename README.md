# Live Subtitle Translator

Un traductor de subtítulos en tiempo real que captura audio del micrófono y muestra transcripciones instantáneas usando inteligencia artificial local.

## Características

- 🎤 Captura de audio en tiempo real desde micrófono
- 🤖 Transcripción local usando faster-whisper (sin internet)
- 🖥️ Interfaz gráfica moderna con PySide6
- ⚡ Procesamiento optimizado para GPU/CPU
- 📦 Compilación a ejecutable standalone (.exe)

## Requisitos del Sistema

### Windows
- Windows 10/11 (64-bit)
- Micrófono funcional
- 4GB RAM mínimo (8GB recomendado)

### Para Desarrollo
- Python 3.9+
- uv (gestor de paquetes)
- PortAudio (para captura de audio)

## Instalación Rápida (.exe)

1. Descarga el archivo `LiveSubtitleTranslator.exe` desde Releases
2. Ejecuta el archivo
3. Permite el acceso al micrófono cuando se solicite
4. ¡Empieza a hablar y ve los subtítulos en tiempo real!

## Instalación para Desarrollo

### 1. Instalar uv
```bash
# Windows
curl -LsSf https://astral.sh/uv/install.ps1 | powershell

# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clonar y configurar proyecto
```bash
git clone https://github.com/JahazielHernandezHoyos/live-subtitle-translator.git
cd live-subtitle-translator
uv sync
```

### 3. Ejecutar aplicación
```bash
uv run python run_app.py
```

## Compilar Ejecutable

Para crear tu propio archivo .exe:

```bash
# Instalación automática y compilación
uv run python build_exe_auto.py

# O compilación manual
uv run python build_exe.py

# Compilación mínima (más rápida)
uv run python build_minimal.py
```

El ejecutable se generará en la carpeta `dist/`.

## Uso

1. **Ejecuta la aplicación**
   - Desde .exe: Doble clic en `LiveSubtitleTranslator.exe`
   - Desde código: `uv run python run_app.py`

2. **Configuración inicial**
   - La aplicación descargará automáticamente el modelo de IA (primera vez)
   - Permite el acceso al micrófono

3. **Transcripción en tiempo real**
   - Habla cerca del micrófono
   - Los subtítulos aparecerán automáticamente
   - La ventana se puede redimensionar y mover

## Arquitectura Técnica

### Componentes Principales

- **`src/real_audio_capture.py`**: Captura de audio usando sounddevice
- **`src/real_speech_to_text.py`**: Transcripción con faster-whisper
- **`src/gui/main_window.py`**: Interfaz gráfica con PySide6
- **`src/main.py`**: Coordinador principal de la aplicación

### Dependencias Clave

- **faster-whisper**: Modelo de transcripción local optimizado
- **PySide6**: Framework de interfaz gráfica Qt6
- **sounddevice**: Captura de audio de alta calidad
- **torch**: Backend de machine learning

## Solución de Problemas

### Error: "No se puede acceder al micrófono"
- Verifica que el micrófono esté conectado
- Permite el acceso en configuración de Windows
- Prueba con otro dispositivo de audio

### Error: "PortAudio library not found"
- En desarrollo: `uv add pyaudio` o instala PortAudio manualmente
- En .exe: El problema debería estar resuelto automáticamente

### Rendimiento lento
- El modelo se descarga automáticamente la primera vez
- En hardware más lento, considera usar modelo "base" en lugar de "small"
- Cierra otras aplicaciones que usen mucha CPU

### Error de compilación
- Usa `build_minimal.py` para una compilación más rápida
- Verifica que todas las dependencias estén instaladas: `uv sync`

## Desarrollo

### Ejecutar tests
```bash
uv run pytest
```

### Estructura del proyecto
```
live-subtitle-translator/
├── src/
│   ├── real_audio_capture.py    # Captura de audio real
│   ├── real_speech_to_text.py   # Transcripción real
│   ├── main.py                  # Aplicación principal
│   ├── config.py                # Configuración
│   └── gui/
│       └── main_window.py       # Interfaz gráfica
├── tests/                       # Tests unitarios
├── build_exe_auto.py           # Script de compilación automática
├── pyproject.toml              # Configuración del proyecto
└── README.md                   # Esta documentación
```

## Contribuir

1. Fork el repositorio
2. Crea una rama para tu feature: `git checkout -b feature/nueva-funcionalidad`
3. Commit tus cambios: `git commit -m "Agrega nueva funcionalidad"`
4. Push a la rama: `git push origin feature/nueva-funcionalidad`
5. Abre un Pull Request

## Licencia

MIT License - ve el archivo `LICENSE` para más detalles.

## Reconocimientos

- **OpenAI Whisper**: Modelo base de transcripción
- **faster-whisper**: Implementación optimizada
- **PySide6**: Framework de interfaz gráfica
- **uv**: Gestor de paquetes Python moderno