.PHONY: validate validate-ci

validate:
	python3 tools/validate_md.py

validate-ci:
	python3 tools/validate_md.py --ci
