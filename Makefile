# Static site for the knowledge base.
#   make setup   - create .venv and install MkDocs (once)
#   make serve   - live preview at http://127.0.0.1:8000
#   make build   - build the static site into ./site (deploy that folder)
#   make clean   - remove build output

ifeq ($(OS),Windows_NT)
  PY_SYS ?= python
  VENV_PY := .venv/Scripts/python
else
  PY_SYS ?= python3
  VENV_PY := .venv/bin/python
endif

.PHONY: setup build serve clean

setup:
	$(PY_SYS) -m venv .venv
	$(VENV_PY) -m pip install -r requirements.txt

build:
	$(VENV_PY) scripts/build_site.py build

serve:
	$(VENV_PY) scripts/build_site.py serve

clean:
	$(VENV_PY) -c "import shutil; shutil.rmtree('build', True); shutil.rmtree('site', True)"
