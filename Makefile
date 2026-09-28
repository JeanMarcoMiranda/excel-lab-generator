PY := .venv/bin/python
PY_SISTEMA := python3

.PHONY: gen verificar preview diff test lint ayuda

## Genera laboratorios y planillas en salida/
gen:
	$(PY) main.py

## Genera y verifica los archivos con verificar.py (niveles 1/2 + asserts)
verificar: gen
	$(PY) verificar.py

## Corre la suite de tests (pytest)
test:
	$(PY) -m pytest tests/ -q

## Revisa el estilo del codigo con ruff
lint:
	$(PY) -m ruff check main.py verificar.py config modulos tests

## Renderiza cada libro de salida/ a PDF en salida/preview/ (revision visual)
preview:
	$(PY) verificar.py --preview

## Compara dos libros celda a celda (requiere `xl`)
diff:
	@if [ -z "$$A" ] || [ -z "$$B" ]; then \
		echo "Uso: make diff A=antiguo.xlsx B=nuevo.xlsx"; \
		exit 1; \
	fi
	$(PY) verificar.py --diff "$$A" "$$B"

ayuda:
	@grep -E '^[a-zA-Z_-]+:' Makefile | cut -d: -f1 | sort -u