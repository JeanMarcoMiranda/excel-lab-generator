"""Errores de celda intencionales del contenido.

Si un libro muestra a proposito un valor de error (p. ej. un solucionario que
ensena como se ve #DIV/0!), registralo aqui para que ``verificar.py`` no lo
bloquee. Formato::

    ERRORES_ESPERADOS = {
        "Archivo.xlsx": {("99_Solucionario_Docente", "B58"): "#DIV/0!"},
    }

Cualquier otro ``error_value`` bloquea la verificacion.
"""

ERRORES_ESPERADOS = {}
