# Guía para tu primer proyecto Python

## 1. Prueba el flujo

Abre una terminal en el proyecto. Consulta `python -m studylog --help` y
registra una sesión con un tema entre comillas. Sin comillas, la terminal
separa las palabras y la aplicación recibe argumentos distintos. Usa
`list` para comprobar los datos y `summary` para sumar el tiempo por tema.

## 2. Sigue el dato por el código

1. `argparse` recibe un subcomando y convierte los minutos a un entero.
2. `Session` es un objeto inmutable que valida tema, duración (1 a 1440
   minutos) y fecha. `parse_day` solo acepta `AAAA-MM-DD`.
3. `load_sessions` lee una lista JSON. Valida los campos y las sesiones
   antes de devolverlas al programa. Un archivo ausente equivale a una
   lista vacía. Una lectura inválida falla en lugar de descartar los datos.
4. `save_sessions` serializa los datos en un archivo temporal en el mismo
   directorio y reemplaza el original cuando termina de escribir. Esto
   evita dejar un archivo original parcialmente escrito si falla el
   reemplazo.
5. `summarize` usa un diccionario para acumular minutos por tema. Ordena
   por minutos de mayor a menor, y por nombre en caso de empate.

Ejemplo de archivo local:

```json
[
  {"topic": "Python", "minutes": 35, "day": "2026-12-13"}
]
```

## 3. Límites y decisiones

- Dos ejecuciones que escriban el mismo archivo a la vez pueden perder
  actualizaciones. El reemplazo atómico no coordina escritores. Usa una
  sola instancia, o prueba SQLite como continuación.
- Cada operación lee todo el archivo. Es una elección simple para un
  diario pequeño, no una solución para grandes volúmenes.
- Las mayúsculas se conservan: `IA` y `ia` son temas distintos. Una sesión
  repetida se cuenta como otra entrada.
- No hay sincronización ni cifrado. Es un diario local; no guardes
  información sensible en los nombres de los temas.

## 4. Ejercicio guiado: resumen por fechas

Añade `summary --since AAAA-MM-DD` como filtro inclusivo. Reutiliza
`parse_day` y filtra con `session.day >= since_day` **antes** de agrupar.
Prepara una prueba con tres fechas (antes, igual y después del límite)
y verifica que el total incluye las dos últimas. Añade otro caso para un
límite inválido y comprueba que la salida de error no modifica el diario.
