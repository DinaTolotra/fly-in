MAP ?= maps/easy/01_linear_path.txt


install:
	@echo "Installing python version 3.13..."
	@uv python install 3.13
	@echo "Installing dependencies..."
	@uv -n sync

cli:
	@echo "Launching the program's CLI..."
	@uv run python main.py $(MAP)

gui:
	@echo "Launching the program's CLI..."
	@uv run python main.py --gui $(MAP)
