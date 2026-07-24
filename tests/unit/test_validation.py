import pytest
from pydantic import BaseModel, Field

from api.validation import parse_args, parse_body, parse_form


class SampleBody(BaseModel):
    name: str = Field(min_length=1)
    qty: int = Field(ge=0)


@pytest.mark.unit
def test_parse_decorators(app):
    @parse_body(SampleBody)
    def body_view(payload: SampleBody):
        return payload.name, payload.qty

    @parse_args(SampleBody)
    def args_view(query: SampleBody):
        return query.name, query.qty

    @parse_form(SampleBody)
    def form_view(payload: SampleBody):
        return payload.name, payload.qty

    with app.test_request_context(
        '/x',
        method='POST',
        json={'name': 'a', 'qty': 1},
    ):
        assert body_view() == ('a', 1)

    with app.test_request_context('/x?name=b&qty=2'):
        assert args_view() == ('b', 2)

    with app.test_request_context(
        '/x',
        method='POST',
        data={'name': 'c', 'qty': '3'},
    ):
        assert form_view() == ('c', 3)

    with app.test_request_context('/x', method='POST', data={'name': 'd', 'qty': '1'}):
        assert form_view() == ('d', 1)

    with app.test_request_context('/x', method='POST', json=None):
        with pytest.raises(Exception):
            body_view()
