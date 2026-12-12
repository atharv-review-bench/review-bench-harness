# Test case

A small change with an obvious bug, used only to test `run.py` on a real PR. It
is never scored and has nothing to do with the eight cases. The bug: the
discount is a percentage, but the code subtracts it as an amount.

Its repository holds `orders.py` on `pilot/base` and `change.patch` on `pilot/00`.
