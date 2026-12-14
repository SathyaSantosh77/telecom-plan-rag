.PHONY: install test lint ask

install:
	pip install -r requirements.txt pytest ruff

test:
	pytest -q

lint:
	ruff check .

ask:
	python ask.py "best BYOD plan under \$$60" --show-plans
