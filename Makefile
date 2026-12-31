all: init test
.PHONY: init all

init:
	uv sync

test:
	uv run flake8 ./src ./tests
	uv run python -m unittest -v
