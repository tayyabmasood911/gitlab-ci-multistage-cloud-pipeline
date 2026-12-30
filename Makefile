.PHONY: help lint test validate clean

help:
	@echo "Available commands:"
	@echo "  make lint      - Lint YAML manifests, .gitlab-ci.yml, and app JS"
	@echo "  make test      - Run pytest and Node unit tests"
	@echo "  make validate  - Run lint and test checks"
	@echo "  make clean     - Remove Python cache artifacts"

lint:
	yamllint -d "{extends: relaxed, rules: {line-length: disable}}" .gitlab-ci.yml k8s/ templates/ .github/workflows/ci.yml
	python3 scripts/lint_gitlab_ci.py
	npm run lint

test:
	pytest tests/test_validation.py -v
	npm test

validate: lint test

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
