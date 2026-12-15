from schema import State, RouterDecision
from llm import structured_llm
from prompts import DECISION_PROMPT
from langchain_core.messages import HumanMessage, SystemMessage
from datetime import date
from typing import Literal

# Decision and Router nods
def decision_node(state: State) -> dict:
  decider = structured_llm(RouterDecision)
  decision = decider.invoke(
    [
      SystemMessage(content=DECISION_PROMPT.format(today=date.today())),
      HumanMessage(content=f"Topic: {state.topic}")
    ]
  )
  return {
    "needs_research": decision.needs_research,
    "mode": decision.mode,
    "queries": decision.queries
  }

def router_node(state: State) -> Literal["research", "orchestrator"]:
  return "research" if state.needs_research else "orchestrator"


