.PHONY: fetch validate build check test format
fetch validate build check:
	uv run --frozen art-history $@
test:
	uv run --frozen pytest
format:
	uv run --frozen ruff check --fix .
	uv run --frozen ruff format .
