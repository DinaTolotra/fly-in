MAP ?= maps/easy/01_linear_path.txt

.PHONY: install run gui lint lint-strict clean re

install:
	@uv python install 3.13
	@uv -n sync

lint:
	@uv run mypy --exclude=.venv .
	@uv run flake8 --exclude=.venv .

lint-strict: lint
	@uv run mypy --strict --exclude=.venv .

clean:
	@rm -rf __pycache__ .mypy_cache

fclean: clean
	@rm -rf .venv

re: clean install

run:
	@uv run python main.py $(MAP)

gui:
	@uv run python main.py --gui $(MAP)
