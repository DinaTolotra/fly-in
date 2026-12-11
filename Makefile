MAP ?= maps/easy/01_linear_path.txt

.PHONY: install run gui debug lint lint-strict clean fclean re

install:
	@uv python install 3.13
	@uv -n sync

run:
	@uv run python main.py $(MAP)

gui:
	@uv run python main.py --gui $(MAP)

debug:
	@uv run python -m pdb main.py $(MAP)

lint:
	@uv run mypy --exclude=.venv --warn-return-any \
		--warn-unused-ignores --ignore-missing-imports \
		--disallow-untyped-defs --check-untyped-defs .
	@uv run flake8 --exclude=.venv .

lint-strict: lint
	@uv run mypy --strict --exclude=.venv .

clean:
	@rm -rf __pycache__ .mypy_cache

fclean: clean
	@rm -rf .venv

re: clean install
