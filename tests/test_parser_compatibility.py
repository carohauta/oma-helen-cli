"""Parser compatibility checks for the dependency-range experiment."""

from unittest.mock import MagicMock, patch

from bs4 import BeautifulSoup

from helenservice.helen_session import HelenSession
from helenservice.price_client import HelenPriceClient


def test_oauth_form_helpers_with_current_beautifulsoup() -> None:
    soup = BeautifulSoup(
        '<form action="https://example.test/continue">'
        '<input name="code" value="code-value">'
        '<input name="state" value="state-value">'
        "</form>",
        "html.parser",
    )
    session = HelenSession()

    assert session._get_html_form_url(soup) == "https://example.test/continue"
    assert session._get_html_input_value(soup, "code") == "code-value"
    assert session._get_html_input_value(soup, "state") == "state-value"


def test_market_price_selectors_with_current_soupsieve() -> None:
    response = MagicMock()
    response.text = "<table><tr><td>1,23 c/kWh</td><td><strong>2,34 c/kWh</strong></td><td>3,45 c/kWh</td></tr></table>"

    with patch("helenservice.price_client.get", return_value=response):
        prices = HelenPriceClient().get_market_price_prices()

    assert prices.last_month == 1.23
    assert prices.current_month == 2.34
    assert prices.next_month == 3.45


def test_exchange_price_selector_with_current_soupsieve() -> None:
    response = MagicMock()
    response.text = '<span class="product-info-block__data--price">0,38</span>'

    with patch("helenservice.price_client.get", return_value=response):
        prices = HelenPriceClient().get_exchange_prices()

    assert prices.margin == 0.38
