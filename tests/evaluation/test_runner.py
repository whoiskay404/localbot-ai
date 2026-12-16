from localbot.evaluation.runner import run


def test_offline_evaluation_reports_known_misses(root):
    result = run(root)
    analyzer = result["analyzer"]
    assert (analyzer["fp"], analyzer["fn"]) == (0, 2)  # indirect SQL and path traversal are not detected
    assert result["retrieval"]["hit_rate_at_3"] == 1.0
