# Free local checks. Run these before the manual GitHub workflow.
PYTHON ?= python3
# The rules hold hashes of blocked names, so they are not in this repo. Point RULES at your private copy.
RULES ?= ../unreal-tooling-portfolio/tools/public_scan_rules.json

.PHONY: ci check build scan scan-dist

ci: check build scan scan-dist

check:
	node scripts/check-site.mjs

build:
	npm run build

scan:
	$(PYTHON) tools/public_scan.py --root . --rules $(RULES)

# The built site, too: the scan reads text files under dist/.
scan-dist:
	$(PYTHON) tools/public_scan.py --root dist --rules $(RULES)
