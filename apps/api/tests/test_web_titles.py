"""Page titles for sources."""

import pytest

from app.pipeline.collectors.web import html_to_text


@pytest.mark.parametrize(
    "prompt",
    ["Become an Independent member to bookmark this article", "Sign in to continue reading this"],
)
def test_a_sign_up_prompt_is_not_the_title(prompt):
    html = f"<title>Site</title><h1>{prompt}</h1><h1>Squid: Bright Green Field review</h1>"
    assert html_to_text(html)[0] == "Squid: Bright Green Field review"


def test_the_page_title_is_used_when_the_only_heading_is_a_prompt():
    html = "<title>The review</title><h1>Subscribe</h1>"
    assert html_to_text(html)[0] == "The review"


def test_an_ordinary_headline_that_mentions_members_is_kept():
    html = "<title>Site</title><h1>Band member to release solo record</h1>"
    assert html_to_text(html)[0] == "Band member to release solo record"
