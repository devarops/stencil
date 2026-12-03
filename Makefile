.PHONY: acceptance tests

# The unit suite stays separate from the BDD acceptance tests.
# Until the mutation phase adds the lower-level tests, the unit suite is empty
# and pytest exits 5; treat that as an empty suite rather than a failure.
tests:
	pytest --verbose tests --ignore-glob='*_acceptance_*.py' || test $$? -eq 5

acceptance:
	pytest --verbose tests/test_acceptance_*.py
