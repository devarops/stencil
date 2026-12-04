.PHONY: acceptance approve mutants print print-check review tests

# The unit suite stays separate from the BDD acceptance tests.
# Until the mutation phase adds the lower-level tests, the unit suite is empty
# and pytest exits 5; treat that as an empty suite rather than a failure.
tests:
	pytest --verbose tests --ignore-glob='*_acceptance_*.py' || test $$? -eq 5

acceptance:
	pytest --verbose tests/test_acceptance_*.py

print:
	python3 tests/printer/print.py

print-check:
	python3 tests/printer/print.py --check

review:
	python3 tests/printer/review.py

approve:
	python3 tests/printer/approve.py

# mutmut 3 reads source_paths from pyproject.toml. PATHS narrows the run to the
# changed modules through mutmut's mutant-name wildcards.
mutants:
	mutmut run $(foreach path,$(PATHS),$(subst /,.,$(basename $(path)))*)
