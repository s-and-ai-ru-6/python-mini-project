# R26-T050 evidence

- Contract: `["Level", "cat", "radar"]` returns `["Level", "radar"]`; matching lowercases for comparison while output preserves spelling and order.
- Empty-word policy: `""` is a palindrome and is returned by the importable function.
- The CLI is guarded by `if __name__ == "__main__"`; importing the module prints nothing and does not prompt.
- Mutation check: a deliberate case-sensitive mutant is rejected by the contract assertion.
- Registry: the `Palindrome Finder` entry points to the new importable module; the focused test checks the registered path exists.
- Automated command: `python3 work/R26-T050/check.py` (which runs `python3 -m unittest discover -s utilities/Palindrome-Finder -p "test_*.py"`).
- Result: 6 tests passed using Python 3.11.17.
- Repository registry validation was also run with `python3.11 utils/registry_validator.py --strict`; it still reports unrelated existing problems (`security` is not an allowed category for Advanced Password Manager, plus pre-existing unregistered folders). The new Palindrome Finder path is not reported as unregistered.
