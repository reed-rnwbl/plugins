#!/usr/bin/env python3
from __future__ import annotations

import unittest

from inspect_pr_checks import extract_failure_snippet


class ExtractFailureSnippetTest(unittest.TestCase):
    def test_prefers_actionable_rspec_failure_over_wrapper_tail(self) -> None:
        log = """Run bundle exec rspec
Failures:

  1) TimeCard persists changes
     Failure/Error: expect(result).to be_success
       expected success, got ActiveRecord::Deadlocked

     # ./spec/models/time_card_spec.rb:10
     # ./spec/rails_helper.rb:20
     # ./spec/spec_helper.rb:30
     # ./vendor/bundle/rspec.rb:40
     # ./vendor/bundle/runner.rb:50

Finished in 12.3 seconds
1 example, 1 failure
Failed examples:
rspec ./spec/models/time_card_spec.rb:9
Error: Process completed with exit code 1.
Post-signoff wrapper failed
"""

        snippet = extract_failure_snippet(log, max_lines=7, context=20)

        self.assertIn("Failure/Error:", snippet)
        self.assertIn("ActiveRecord::Deadlocked", snippet)
        self.assertNotIn("Failed examples:", snippet)
        self.assertNotIn("Post-signoff wrapper failed", snippet)

    def test_prefers_python_assertion_details_over_a_later_wrapper_failure(self) -> None:
        log = """Traceback (most recent call last):
  File "test_widget.py", line 12, in test_widget
    assert widget.ready
AssertionError: widget was not ready
cleanup failed
Error: Process completed with exit code 1.
"""

        snippet = extract_failure_snippet(log, max_lines=4, context=2)

        self.assertIn("AssertionError: widget was not ready", snippet)
        self.assertNotIn("Process completed", snippet)

    def test_falls_back_to_generic_failure_marker(self) -> None:
        log = "setup complete\ncustom build step failed\ncleanup complete\n"

        snippet = extract_failure_snippet(log, max_lines=3, context=1)

        self.assertIn("custom build step failed", snippet)


if __name__ == "__main__":
    unittest.main()
