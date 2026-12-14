# Diario de estudio con Python

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3670A0?logo=python&logoColor=ffdd54)](https://www.python.org/)
[![Pruebas con unittest](https://img.shields.io/badge/Pruebas-unittest-5B6472)](https://docs.python.org/3/library/unittest.html)

Registra cuánto estudias, en qué temas y qué días. Es un primer proyecto
para practicar la línea de comandos, funciones, validación, ordenación y
persistencia en archivos. No usa IA ni depende de paquetes externos.

## Empezar

Necesitas Python 3.11 o posterior. Ejecuta los comandos desde la raíz del
repositorio (`python3` también sirve si tu terminal no reconoce `python`):

```bash
python -m studylog --help
python -m studylog add "Python" 35 --date 2026-12-13
python -m studylog add "Python" 25 --date 2026-12-14
python -m studylog add "Análisis de datos" 20 --date 2026-12-14
python -m studylog list
python -m studylog summary
```

Salida de `summary` con esas tres sesiones en un archivo nuevo:

```text
Python: 60 min
Análisis de datos: 20 min
Total: 80 min (3 sesiones)
```

Si omites `--date`, se usa la fecha local. Los datos se escriben en
`.study-sessions.json`, ignorado por Git. Para usar otro archivo, pon
`--store` **antes** del subcomando y usa una carpeta existente:

```bash
python -m studylog --store practica.json add "Python" 10
python -m studylog --store practica.json summary
```

No subas tus registros personales a Git. Si usas un nombre alternativo,
añádelo a tu exclusión local de Git o guárdalo fuera del repositorio.

## Pruebas y documentación

```bash
python -m unittest discover -s tests -v
```

- [Guía paso a paso, arquitectura y ejercicio](docs/guia.md)
- `studylog/model.py`: validación y agregación.
- `studylog/storage.py`: lectura y escritura JSON.
- `studylog/__main__.py`: interfaz de línea de comandos.
