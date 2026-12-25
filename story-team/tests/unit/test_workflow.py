"""Тести оркестрації графа на підмінній моделі."""
 
import asyncio
 
from app.agent import build_workflow
from app.nodes import MAX_DRAFTS
from run_cli import run_once
from tests.scripted import ScriptedLlm
from tests.fixtures import APPROVE, GOOD, NORMALIZATION, REQUEST, INDEXES
 
 
def run(script):
    model = ScriptedLlm(model="scripted", script=script)
    return asyncio.run(run_once(build_workflow(model), REQUEST)), model
 
 
def test_approved_on_first_round():
    result, model = run({
        "database designer": [GOOD],
        "database normalization specialist": [NORMALIZATION],
        "database indexing specialist": [INDEXES],
        "lead database reviewer": [APPROVE],
    })

    state = result["state"]

    assert state["stop_reason"] == "approved" and state["drafts"] == 1
    assert "## Рекомендовані індекси" in state["report"]

    assert sorted(model.calls) == [
        "database designer",
        "database indexing specialist",
        "database normalization specialist",
        "lead database reviewer",
    ]
 
 
def test_revise_loop_then_approve():
    result, model = run({
        "database designer": [GOOD, GOOD],
        "database normalization specialist": [NORMALIZATION],
        "database indexing specialist": [INDEXES],
        "lead database reviewer": [
            {
                "decision": "REVISE",
                "comments": ["Уточни типи даних стовпців."]
            },
            APPROVE,
        ],
    })

    assert result["state"]["drafts"] == 2
    assert model.calls.count("database designer") == 2
 
 
def test_loop_is_bounded():
    result, model = run({
        "database designer": [GOOD],
        "database normalization specialist": [NORMALIZATION],
        "database indexing specialist": [INDEXES],
        "lead database reviewer": [
            {
                "decision": "REVISE",
                "comments": ["Доопрацюй схему."]
            }
        ],
    })

    assert result["state"]["stop_reason"] == "max_drafts"
    assert model.calls.count("lead database reviewer") == MAX_DRAFTS
 
 
def test_bad_format_goes_back_without_reviewers():
    bad = {
        **GOOD,
        "tables": [
            {**GOOD["tables"][0], "primary_key": []},
            GOOD["tables"][1],
        ],
    }

    result, model = run({
        "database designer": [bad, GOOD],
        "database normalization specialist": [NORMALIZATION],
        "database indexing specialist": [INDEXES],
        "lead database reviewer": [APPROVE],
    })

    assert model.calls[:2] == [
        "database designer",
        "database designer",
    ]

    assert result["state"]["stop_reason"] == "approved"
 
 
def test_short_request_is_rejected_without_llm():
    model = ScriptedLlm(model="scripted", script={})

    result = asyncio.run(
        run_once(build_workflow(model), "БД")
    )

    assert model.calls == []
    assert any("Запит відхилено" in r["text"] for r in result["trace"])

