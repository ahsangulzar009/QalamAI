from schema import State, RouterDecision, Plan
from llm import structured_llm
from prompts import DECISION_PROMPT, ORCH_SYSTEM
from langchain_core.messages import HumanMessage, SystemMessage
from datetime import date
from typing import Literal
from tavily_search import tavily_search
from langgraph.types import Send


# Decision and Router nods
def decision_node(state: State) -> dict:
    decider = structured_llm(RouterDecision)
    decision = decider.invoke(
        [
            SystemMessage(content=DECISION_PROMPT.format(today=date.today())),
            HumanMessage(content=f"Topic: {state.topic}"),
        ]
    )
    return {
        "needs_research": decision.needs_research,
        "mode": decision.mode,
        "queries": decision.queries,
    }


def router_node(state: State) -> Literal["research", "orchestrator"]:
    return "research" if state.needs_research else "orchestrator"


# Research Node
def research_node(state: State):
  queries = state.queries[:3]
  seen = {}
  for query in queries:
    for item in tavily_search(query, max_results=4):
      seen.setdefault(str(item.url), item)
  return {"evidence": list(seen.values())[:12]}


#Orchestrator Node
def orchestrator_node(state: State):
    planner = structured_llm(Plan)
    mode = state.mode or "closed_book"
    evidence = "\n".join(
        f"- {e.title} | {e.url} | {e.snippet or ''}" for e in state.evidence
    )

    plan = planner.invoke(
       [
          SystemMessage(content=ORCH_SYSTEM),
          HumanMessage(
             content = (
                f"Topic: {state.topic}\n"
                f"Mode: {mode}\n\n"
                f"Evidence (Only use for fresh claims; maybe empty)"
                f"{evidence or None}"
             )
          )
       ]
    )

    if plan is None:
       raise ValueError(
          "orchestrator_node: LLM return None"
          "This usually means the model does not support structured output."
       )

    return {"plane": plan}


# Fanout
def fanout(state: State):
   plan = state.plan

   if plan is None:
      raise ValueError(
      "fanout_node: orchestrator node did not produce a valid Plan."
      )

   return [
      Send(
         "writer",
         {
            "task": task,
            "topic": state.topic,
            "mode": state.mode,
            "plan": plan,
            "evidence": [e for e in state.evidence]
         }
      ) for task in plan.tasks
   ]
