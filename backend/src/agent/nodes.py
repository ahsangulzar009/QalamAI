from src.agent.schema import State, RouterDecision, Plan
from src.agent.llm import structured_llm, llm
from src.agent.prompts import DECISION_PROMPT, ORCH_SYSTEM, WRITER_PROMPT
from langchain_core.messages import HumanMessage, SystemMessage
from datetime import date
from typing import Literal
from src.agent.tavily_search import tavily_search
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


def router(state: State) -> Literal["research", "orchestrator"]:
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

    return {"plan": plan}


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

def writer_node(payload: dict) -> dict:
   task = payload["task"]
   plan = payload["plan"]
   evidence = payload["evidence"]

   evidence_text = "\n".join(
      f"- {e.title} | {e.url} | {e.snippet or ''}" for e in evidence
    )
   response = llm.invoke([
        SystemMessage(content=WRITER_PROMPT),
        HumanMessage(content=(
            f"Blog title: {plan.blog_title}\n"
            f"Audience: {plan.audience}\n"
            f"Tone: {plan.tone}\n"
            f"Blog kind: {plan.blog_kind}\n"
            f"Constraints: {', '.join(plan.constraints) or 'None'}\n\n"
            f"Task title: {task.title}\n"
            f"Goal: {task.goal}\n"
            f"Bullets:\n" + "\n".join(f"- {b}" for b in task.bullets) + "\n"
            f"Target words: {task.target_words}\n"
            f"requires_code: {task.requires_code}\n"
            f"requires_citations: {task.requires_citations}\n\n"
            f"Evidence:\n{evidence_text or 'None'}"
        )),
    ])

   return {"sections": [(task.id, response.text)]}


def reducer_node(state: State) -> dict:
   body = "\n\n".join(text for _, text in sorted(state.sections))
   return {"final": f"# {state.plan.blog_title}\n\n{body}"}