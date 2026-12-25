"""Базова лінія: один агент виконує роботу всієї команди за один виклик."""
 
from google.adk import Agent
from google.adk.models.base_llm import BaseLlm
from pydantic import BaseModel
 
from .agents import LANGUAGE
from .schemas import NormalizationReview, IndexReview, DatabaseSchema
 
 
class SoloResult(BaseModel):
    """Імена полів збігаються з ключами стану команди: їх читають render_report і metrics."""

    db_schema: DatabaseSchema
    normalization_review: NormalizationReview
    index_review: IndexReview
 
 
def build_solo_agent(model: BaseLlm | str) -> Agent:
    return Agent(
        name="solo",
        model=model,
        instruction=f"""
You are a whole database design team in one person. For the request:
1) design ONE relational database schema with tables, columns,
   data types, primary keys, foreign keys and assumptions;
2) as a normalization checker identify the highest normal form,
   list normalization issues and recommendations;
3) as an index advisor recommend indexes, specifying tables,
   ordered columns and reasons for each proposed index.
Every table must have a primary key.
Foreign keys must reference existing tables.
{LANGUAGE}
""",
        output_schema=SoloResult,
        output_key="solo",
    )

