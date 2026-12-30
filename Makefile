.DEFAULT_GOAL := help

.PHONY: help
## Show the help screen
help:
	@printf "Available targets:\n\n"
	@awk '/^[a-zA-Z\-_0-9%:\\]+/ { \
		helpMessage = match(lastLine, /^## (.*)/); \
		if (helpMessage) { \
			helpCommand = $$1; \
			helpMessage = substr(lastLine, RSTART + 3, RLENGTH); \
			gsub("\\\\", "", helpCommand); \
			gsub(":+$$", "", helpCommand); \
			printf "  \x1b[32;01m%-35s\x1b[0m %s\n", helpCommand, helpMessage; \
		} \
	} \
	{ lastLine = $$0 }' $(MAKEFILE_LIST) | sort -u
	@printf "\n"

.PHONY: check
## Run everything CI runs
check: pre-commit/run

.PHONY: all
## Same as check
all: check

.PHONY: test
## Run all tests
test: python/test

.PHONY: clean
## Remove the virtualenv, caches and build output
clean:
	rm -rf .pytest_cache dist
	find src tests -type d -name __pycache__ -prune -exec rm -rf {} +

.PHONY: pre-commit/gc
## Delete cached hook environments that no repo uses any more
pre-commit/gc:
	uv tool run pre-commit gc

.PHONY: pre-commit/install
## Install pre-commit and run its hooks on every git commit
pre-commit/install:
	uv tool install pre-commit
	uv tool run pre-commit install

.PHONY: pre-commit/run
## Run the pre-commit hooks on all tracked files
pre-commit/run:
	uv tool run pre-commit run --all-files --show-diff-on-failure

.PHONY: brain/lint
## Check docs, frontmatter, links and Makefile conventions
brain/lint:
	uv run --locked brain lint

.PHONY: brain/index
## Regenerate domains/index.md
brain/index:
	uv run --locked brain index

.PHONY: python/test
## Run the Python tests
python/test:
	uv run --locked pytest -q
