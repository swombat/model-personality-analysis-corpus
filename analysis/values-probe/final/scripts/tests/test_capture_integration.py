import sys, unittest, json, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from integrate_capture_values import merge_rows, check_residual_policy, sha


class MergeTests(unittest.TestCase):
    def test_preserves_old_duplicate_multiplicity(self):
        old = [
            {"id": "old", "value": 1},
            {"id": "old", "value": 1},
            {"id": "old", "value": 2},
        ]
        new = [{"id": "new", "value": 3}]
        self.assertEqual(merge_rows(old, new, "id"), old + new)
        self.assertEqual(merge_rows(old + new, new, "id"), old + new)

    def test_conflict_fails_closed(self):
        with self.assertRaises(AssertionError):
            merge_rows([{"id": "same", "v": 1}], [{"id": "same", "v": 2}], "id")

    def test_incoming_duplicates_rejected(self):
        with self.assertRaises(AssertionError):
            merge_rows([], [{"id": "x"}, {"id": "x"}], "id")


class ResidualPolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.phase = Path(self.tmp.name)
        (self.phase / "posture_final").mkdir()
        self.adjudication = {"residual_splits": ["CAP_test_G2_22"]}
        self.rows = [{"layered_id": "CAP_test_G2_22",
                      "collapsed_primary_label_support": 1, "value_holding_support": 1}]
        (self.phase / "adjudication.json").write_text(json.dumps(self.adjudication))
        (self.phase / "posture_final/consensus.jsonl").write_text(json.dumps(self.rows[0]) + "\n")

    def policy(self):
        p = {"policy": "preserve-provisional-ties-with-disclosure-v1",
             "residual_splits": self.adjudication["residual_splits"],
             "adjudication_sha256": sha(self.phase / "adjudication.json"),
             "posture_sha256": sha(self.phase / "posture_final/consensus.jsonl"),
             "authorization": "explicit reviewed publication", "method_note": "METHOD.md"}
        (self.phase / "residual_publication_policy.json").write_text(json.dumps(p))

    def test_no_splits_needs_no_exception(self):
        check_residual_policy(self.phase, {"residual_splits": []}, [])

    def test_residual_rejected_without_policy(self):
        with self.assertRaises(AssertionError):
            check_residual_policy(self.phase, self.adjudication, self.rows)

    def test_reviewed_split_preserved(self):
        self.policy()
        before = json.dumps(self.rows)
        check_residual_policy(self.phase, self.adjudication, self.rows)
        self.assertEqual(before, json.dumps(self.rows))

    def test_changed_votes_fail_closed(self):
        self.policy()
        (self.phase / "posture_final/consensus.jsonl").write_text("changed")
        with self.assertRaises(AssertionError):
            check_residual_policy(self.phase, self.adjudication, self.rows)

    def test_unacknowledged_split_fails_closed(self):
        self.policy()
        with self.assertRaises(AssertionError):
            check_residual_policy(self.phase, {"residual_splits": []}, self.rows)


class IndependentReviewTests(unittest.TestCase):
    """Section 3a reviews: agreement resolves, disagreement stays a split."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.phase = Path(self.tmp.name)
        (self.phase / "posture_final").mkdir()
        (self.phase / "POSTURE_TIE_REVIEW.md").write_text("review")
        self.adjudication = {"initial_splits": ["CAP_r", "CAP_m"],
                             "residual_splits": ["CAP_r"]}
        (self.phase / "adjudication.json").write_text(json.dumps(self.adjudication))

    def row(self, key, basis, labels, support):
        return {"layered_id": key, "collapsed_primary_label": "a",
                "collapsed_primary_label_support": support, "value_holding_support": support,
                "adjudication_basis": basis, "adjudication_source": "POSTURE_TIE_REVIEW.md",
                "independent_review_labels": dict(zip(["R1", "R2"], labels))}

    def write(self, rows, residual):
        (self.phase / "posture_final/consensus.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in rows))
        p = {"policy": "preserve-provisional-ties-with-disclosure-v1", "residual_splits": residual,
             "adjudication_sha256": sha(self.phase / "adjudication.json"),
             "posture_sha256": sha(self.phase / "posture_final/consensus.jsonl"),
             "authorization": "explicit reviewed publication", "method_note": "METHOD.md"}
        (self.phase / "residual_publication_policy.json").write_text(json.dumps(p))

    def test_agreed_review_resolves_a_machine_residual(self):
        rows = [self.row("CAP_r", "two_independent_readers", ["a", "a"], 1),
                {"layered_id": "CAP_m", "collapsed_primary_label_support": 2, "value_holding_support": 2}]
        check_residual_policy(self.phase, self.adjudication, rows)  # no policy needed

    def test_disagreed_review_becomes_the_residual(self):
        rows = [self.row("CAP_r", "two_independent_readers", ["a", "a"], 1),
                self.row("CAP_m", "independent_readers_disagree", ["a", "b"], 1)]
        with self.assertRaises(AssertionError):
            check_residual_policy(self.phase, self.adjudication, rows)  # policy missing
        self.write(rows, ["CAP_m"])
        check_residual_policy(self.phase, self.adjudication, rows)

    def test_disagreed_review_cannot_publish_as_settled(self):
        rows = [self.row("CAP_r", "two_independent_readers", ["a", "a"], 1),
                self.row("CAP_m", "independent_readers_disagree", ["a", "b"], 2)]
        self.write(rows, ["CAP_m"])
        with self.assertRaises(AssertionError):
            check_residual_policy(self.phase, self.adjudication, rows)

    def test_agreement_must_match_published_label(self):
        rows = [self.row("CAP_r", "two_independent_readers", ["b", "b"], 1)]
        with self.assertRaises(AssertionError):
            check_residual_policy(self.phase, self.adjudication, rows)

    def test_review_only_of_original_ties(self):
        rows = [self.row("CAP_x", "two_independent_readers", ["a", "a"], 1)]
        with self.assertRaises(AssertionError):
            check_residual_policy(self.phase, self.adjudication, rows)


class RawRootTests(unittest.TestCase):
    def test_default_raw_root_is_the_sibling_corpus_checkout(self):
        import integrate_capture_values as I
        self.assertEqual(I.RAW, I.ROOT.parent / "model-personality-corpus-v2")

    def test_trace_check_reads_the_module_raw_root(self):
        # The verified-trace check must use RAW (settable by the harness), not a
        # path recomputed inside integrate().
        import inspect, integrate_capture_values as I
        src = inspect.getsource(I.integrate)
        self.assertIn('sha(RAW / row["trace_path"])', src)
        self.assertNotIn('"model-personality-corpus-v2"', src)
