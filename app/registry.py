"""Single source of truth for test metadata."""

TEST_REGISTRY: dict[str, dict] = {
    "reaction-time": {
        "title": "Reaction Time",
        "blurb": "Sensorimotor processing speed — tap the circle as soon as it turns green.",
        "metric": "Median RT",
        "unit": "ms",
        "lower_is_better": True,
    },
    "n-back": {
        "title": "2-Back",
        "blurb": "Working memory updating — tap MATCH when the letter matches 2 back.",
        "metric": "Accuracy",
        "unit": "%",
        "lower_is_better": False,
    },
    "digit-span": {
        "title": "Digit Span",
        "blurb": "Verbal short-term memory capacity — recall the digit sequences.",
        "metric": "Longest span",
        "unit": "digits",
        "lower_is_better": False,
    },
}


def is_known_test(test: str) -> bool:
    return test in TEST_REGISTRY
