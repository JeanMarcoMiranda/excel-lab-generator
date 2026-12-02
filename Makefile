PY := .venv/bin/python
PY_SISTEMA := python3

.PHONY: gen lab labs actividad actividades planillas verificar preview diff test lint ayuda

## Genera un laboratorio específico (uso diario): make lab SEMANA=01 [VERIFY=1]
lab:
	@if [ -z "$(SEMANA)" ]; then \
		echo "Uso: make lab SEMANA=01 [VERIFY=1]"; \
		exit 1; \
	fi
	$(PY) main.py --laboratorios --semana $(SEMANA) $(if $(VERIFY),--verificar)

## Genera todos los laboratorios (solo explícito): make labs [VERIFY=1]
labs:
	$(PY) main.py --laboratorios --todos $(if $(VERIFY),--verificar)

## Compatibilidad: gen ahora exige SEMANA (delega en lab para no regenerar todo por accidente)
gen:
	@if [ -z "$(SEMANA)" ]; then \
		echo "Uso: make lab SEMANA=01 | make labs"; \
		exit 1; \
	fi
	$(MAKE) lab SEMANA=$(SEMANA) VERIFY=$(VERIFY)

## Genera una actividad en clase específica: make actividad SEMANA=01 [VERIFY=1]
actividad:
	@if [ -z "$(SEMANA)" ]; then \
		echo "Uso: make actividad SEMANA=01 [VERIFY=1]"; \
		exit 1; \
	fi
	$(PY) main.py --actividades --semana $(SEMANA) $(if $(VERIFY),--verificar)

## Genera todas las actividades en clase: make actividades [VERIFY=1]
actividades:
	$(PY) main.py --actividades --todos $(if $(VERIFY),--verificar)

## Genera las planillas de notas (datos/alumnos/ o, si esta vacio, ejemplos/alumnos/)
planillas:
	$(PY) main.py --planillas $(if $(VERIFY),--verificar)

## Verifica los archivos ya generados en salida/ (no regenera)
verificar:
	$(PY) verificar.py

## Corre la suite de tests (pytest)
test:
	$(PY) -m pytest tests/ $(wildcard contenido/tests) -q

## Revisa el estilo del codigo con ruff
lint:
	$(PY) -m ruff check main.py verificar.py config modulos ejemplos tests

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