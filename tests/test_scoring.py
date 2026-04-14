from prompt_optimizer.scoring import exact_match, token_f1


def test_exact_match_normalizes_case_and_space() -> None:
    assert exact_match(" Hello ", "hello") == 1.0


def test_token_f1_rewards_overlap() -> None:
    assert token_f1("billing team can review", "ask billing team to review") > 0.4

