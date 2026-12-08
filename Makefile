MAP ?= maps/easy/01_linear_path.txt
PYTHON_FILES := $(wildcard *.py)

.PHONY: install run gui lint lint-strict clean re

install:
	@uv python install 3.13
	@uv -n sync

lint:
	@uv run mypy $(PYTHON_FILES)
	@uv run flake8 $(PYTHON_FILES)

lint-strict:
	@uv run mypy --strict $(PYTHON_FILES)
	@uv run flake8 $(PYTHON_FILES)

clean:
	@rm -rf __pycache__ .mypy_cache .pytest_cache .ruff_cache .coverage htmlcov build dist

fclean: clean
	@rm -rf .venv

re: clean install

run:
	@uv run python main.py $(MAP)

gui:
	@uv run python main.py --gui $(MAP)
