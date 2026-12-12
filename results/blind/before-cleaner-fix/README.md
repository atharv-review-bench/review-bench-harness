# Copies made before the cleaner fix

`bench/blind.py` used to strip anything shaped like `<…>`, which also removed text such as `x < 20 … >`.
After the fix, rebuilding all 55 copies changed only `R-3bf6a8`: one diagram line, "Tail jobs < 20 skipped",
had been cut. The copy that was graded is kept here. The restored line repeats a finding the review was
already credited for, so it was added to `results/grades.json` as a duplicate.
