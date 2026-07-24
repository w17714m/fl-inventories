import pytest


@pytest.mark.api
@pytest.mark.slow
def test_ws_route_registered(app):
    rules = [rule.rule for rule in app.url_map.iter_rules()]
    assert '/ws/inventory' in rules
