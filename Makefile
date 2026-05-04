.PHONY: install run test

install:
	pip install -r requirements.txt

run:
	python -m uvicorn app.main:app --reload

test:
	python -m pytest tests/ -v
