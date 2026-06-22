.PHONY: validate validate-ci

validate:
	python3 tools/validate_md.py input/*.md

validate-ci:
	python3 tools/validate_md.py --ci input/*.md
