---
name: verificar-salida
description: "Verifica los libros Excel generados en salida/. Usar SIEMPRE después de ejecutar main.py (o tras editar modulos/config) para validar fórmulas, la fórmula de puntos de las planillas y renderizar la previsualización PDF. Se dispara con 'verificar', 'revisar salida', 'validar xlsx' o tras generar laboratorios/planillas."
metadata:
  version: "1.0"
---

# Verificación de salida (verificar.py)

Después de generar o modificar libros Excel, ejecuta el pipeline de verificación y
**corrige cualquier error antes de entregar**. No declares el trabajo completo si el
verificador señala errores bloqueantes.

## Flujo

1. Ejecuta el pipeline (desde la raíz del repo, venv del proyecto):

   ```bash
   .venv/bin/python verificar.py
   ```

   Si no hay ningún `.xlsx` en `salida/`, genera primero (p. ej. `make lab SEMANA=01`).

2. Interpreta la salida:

   - **Nivel 1 (estático)** — `formula_check.py` de la skill `minimax-xlsx`:
     - `broken_sheet_ref`, `malformed_error_cell`: error bloqueante. Referencias a
       hojas inexistentes → corregir en el generador.
     - `error_value`: error bloqueante salvo las celdas registradas en
       `ERRORES_ESPERADOS` del contenido activo (`<contenido>/verificacion.py`),
       que documenta los errores mostrados a propósito con fines pedagógicos.
     - `unknown_name_ref`: **aviso**, nunca bloquea. Las funciones en español
       (`SUMA`, `SI`, `SUMAR.SI.CONJUNTO`, `CONTAR.SI`…) son falsos positivos del
       heurístico, que espera nombres en inglés.
   - **Assert de planillas** — re-computa `_formula_puntos_tareas` y lo compara con
     la celda escrita. Si difiere → rotura silenciosa de la fórmula de puntos
     (cambiaste bloques, etiquetas u orden). Regenerar y revisar.
   - **Nivel 2 (dinámico)** — `libreoffice_recalc.py` recalcula **solo las
     planillas** (aritmética pura). Los laboratorios NO se recalculan: Calc en
     inglés no evalúa funciones en español y marcaría errores falsos.

3. Si se pide previsualización visual (revisión de layout: celdas amarillas
   contiguas, zebra, encabezados), renderiza a PDF y repórtalos:

   ```bash
   .venv/bin/python verificar.py --preview   # => salida/preview/*.pdf
   ```

4. Comando de un solo paso de CI/local:

   ```bash
   make verificar      # verifica lo ya generado en salida/ (no regenera)
   make preview        # render PDF de todo salida/
   make diff A=a.xlsx B=b.xlsx   # comparar dos libros con `xl` (opcional)
   ```

## Reglas

- Corre `verificar.py` con el **venv del proyecto** (`.venv/bin/python`); los
  scripts de `minimax-xlsx` corren internamente con `python3` (≥ 3.10).
- `salida/` está en `.gitignore`: no committear archivos generados ni `preview/`.
- Si un `error_value` nuevo es legítimo (p. ej. otro ejemplo pedagógico), regístralo
  en `ERRORES_ESPERADOS` de `<contenido>/verificacion.py` con un comentario que explique el porqué;
  no lo cueles en silencio.