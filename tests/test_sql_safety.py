import pytest

from app.services import QuerySafetyError, validate_read_only_sql


TABLES = {("public", "orders"), ("public", "customers")}


def test_accepts_single_select_from_allowed_schema_table():
    validate_read_only_sql(
        "SELECT customers.name, COUNT(orders.id) FROM public.customers "
        "JOIN public.orders ON orders.customer_id = customers.id GROUP BY customers.name",
        TABLES,
    )


def test_accepts_cte_referencing_allowed_table():
    validate_read_only_sql(
        "WITH recent AS (SELECT id FROM public.orders) SELECT id FROM recent",
        TABLES,
    )


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM public.orders",
        "SELECT * FROM public.orders; SELECT * FROM public.customers",
        "SELECT * FROM private.orders",
        "SELECT * FROM public.unknown_table",
        "SELECT * INTO public.orders_copy FROM public.orders",
        "SELECT * FROM public.orders FOR UPDATE",
        "SELECT set_config('statement_timeout', '0', false) FROM public.orders",
        "SELECT pg_sleep(30) FROM public.orders",
        "SELECT 1",
    ],
)
def test_rejects_non_select_or_out_of_scope_queries(sql):
    with pytest.raises(QuerySafetyError):
        validate_read_only_sql(sql, TABLES)
