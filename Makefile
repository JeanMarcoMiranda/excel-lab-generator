PY := .venv/bin/python
PY_SISTEMA := python3

.PHONY: gen lab labs verificar preview diff test lint ayuda

## Genera un laboratorio específico (uso diario): make lab SEMANA=06 [VERIFY=1]
lab:
	@if [ -z "$(SEMANA)" ]; then \
		echo "Uso: make lab SEMANA=06 [VERIFY=1]"; \
		exit 1; \
	fi
	$(PY) main.py --laboratorios --semana $(SEMANA) $(if $(VERIFY),--verificar)

## Genera todos los laboratorios (solo explícito): make labs [VERIFY=1]
labs:
	$(PY) main.py --laboratorios --todos $(if $(VERIFY),--verificar)

## Compatibilidad: gen ahora exige SEMANA (delega en lab para no regenerar todo por accidente)
gen:
	@if [ -z "$(SEMANA)" ]; then \
		echo "Uso: make lab SEMANA=06 | make labs"; \
		exit 1; \
	fi
	$(MAKE) lab SEMANA=$(SEMANA) VERIFY=$(VERIFY)

## Verifica los archivos ya generados en salida/ (no regenera)
verificar:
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