from pydantic import BaseModel, Field, StringConstraints, HttpUrl
from typing import Annotated, Literal, List
import operator

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Mode = Literal["closed_book", "hybrid", "open_book"]


class Section(BaseModel):
    id: int
    title: Text = Field(..., description="Short section heading")
    goal: Text = Field(
        ...,
        description="One sentence describing what the reader should be able to do/understand after this section",
    )
    bullets: List[str] = Field(
        ...,
        min_length=3,
        max_length=6,
        description="3-6 concrete, non-overlapping subcomponents to cover the section",
    )
    target_words: int = Field(
        ..., ge=120, le=500, description="Word count for this section"
    )
    tags: list[str] = Field(default_factory=list, max_length=5)
    requires_research: bool = Field(
        False, description="Needs fresh or factual web information"
    )
    requires_citations: bool = Field(False, description="Claims need sources")
    requires_code: bool = Field(False, description="Needs a code example")


class Plan(BaseModel):
    blog_title: Text
    audience: Text = Field(..., description="Who the blog is for")
    tone: Text = Field(..., description="e.g. practical, beginner-friendly")
    blog_kind: Literal[
        "explainer", "tutorial", "news_roundup", "comparison", "system_design"
    ] = Field("explainer", description="Type of blog that best fits the topic")
    constraints: list[Text] = Field(
        default_factory=list,
        description="Writing rules taken from the user's request, e.g. 'no hype', 'simple language'. Leave empty if none",
    )
    tasks: list[Section] = Field(..., min_length=3, max_length=9)


class EvidenceItem(BaseModel):
    title: str
    url: HttpUrl = Field(
        ..., description="Exact URL from the search results, never invented"
    )
    published_at: str | None = Field(
        None,
        description="YYYY-MM-DD only if stated in the source, otherwise null. Do not guess",
    )
    snippet: str | None = Field(
        None, description="Short relevant excerpt from the source"
    )
    source: str | None = Field(None, description="Website or publisher name")


class EvidencePack(BaseModel):
    evidence: list[EvidenceItem] = Field(default_factory=list)


class RouterDecision(BaseModel):
    needs_research: bool
    mode: Mode = Field(
        ...,
        description="closed_book: no web needed. hybrid: stable topic with some fresh facts. open_book: mostly recent news",
    )
    queries: list[str] = Field(
        default_factory=list, max_length=10, description="Web search queries"
    )


class State(BaseModel):
    topic: str
    mode: Mode = "closed_book"
    needs_research: bool = False
    queries: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)
    plan: Plan | None = None
    sections: Annotated[list[tuple[int, str]], operator.add] = Field(default_factory=list)
    final: str = ""
