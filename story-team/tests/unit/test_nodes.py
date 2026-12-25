from app.nodes import format_issues, render_report
from tests.fixtures import APPROVE, GOOD, NORMALIZATION, INDEXES


def test_format_issues():
    assert format_issues(GOOD) == []

    bad_pk = {
        **GOOD,
        "tables": [
            {**GOOD["tables"][0], "primary_key": []},
            GOOD["tables"][1],
        ],
    }

    assert format_issues(bad_pk)

    bad_fk = {
        **GOOD,
        "tables": [
            GOOD["tables"][0],
            {
                **GOOD["tables"][1],
                "foreign_keys": [
                    {
                        "columns": ["department_id"],
                        "referenced_table": "unknown_table",
                        "referenced_columns": ["id"],
                    }
                ],
            },
        ],
    }

    assert format_issues(bad_fk)


def test_render_report():
    state = {
        "db_schema": GOOD,
        "normalization_review": NORMALIZATION,
        "index_review": INDEXES,
        "verdict": APPROVE,
        "drafts": 1,
        "stop_reason": "approved",
        "format_issues": [],
    }

    report = render_report(state)

    assert "База даних університету" in report
    assert "## Таблиці" in report
    assert "## Нормалізація" in report
    assert "## Рекомендовані індекси" in report
    assert "APPROVE" in report