from typing import Annotated, TypedDict
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage, AIMessage

from tools import get_stock_price, save_report_to_file

# ==========================================
# 1. KONFIGURACJA NARZĘDZI (TOOLS)
# ==========================================

tools = [get_stock_price, save_report_to_file]
tool_node = ToolNode(tools)

# ==========================================
# 2. KONFIGURACJA MODELU I STANU
# ==========================================

model = ChatOllama(model="llama3.1", temperature=0).bind_tools(tools)

class State(TypedDict):
    messages: Annotated[list, "Lista wiadomości w grafie"]

# ==========================================
# 3. LOGIKA GRAFU (NODES)
# ==========================================

def call_model(state: State):
    """Węzeł decyzyjny Agenta."""
    prompt = SystemMessage(content=(
        "Jesteś robotem wykonującym zadania. Twoim zadaniem jest:\n"
        "1. Użyć get_stock_price.\n"
        "2. Użyć save_report_to_file, aby zapisać raport z tą ceną.\n"
        "ZASADY:\n"
        "- NIE pisz kodu Python.\n"
        "- NIE odpowiadaj tekstem, dopóki nie zapiszesz pliku.\n"
        "- Jeśli masz już cenę, Twoim JEDYNYM następnym krokiem jest save_report_to_file.\n"
    ))

    response = model.invoke([prompt] + state["messages"])

    # Bezpiecznik: max 1 tool_call
    if getattr(response, "tool_calls", None) and len(response.tool_calls) > 1:
        response.tool_calls = [response.tool_calls[0]]

    # Jeśli model chce wywołać narzędzie -> puszczamy normalnie
    if getattr(response, "tool_calls", None):
        return {"messages": [response]}

    # Jeśli model nie wywołał narzędzia, ale mamy już cenę w historii — wymuś zapis
    last_price_text = None
    for msg in reversed(state["messages"]):
        content = getattr(msg, "content", "")
        if isinstance(content, str) and content.startswith("Cena ") and " wynosi obecnie " in content:
            last_price_text = content
            break

    if last_price_text:
        report = (
            "Raport z ceny NVDA:\n\n"
            f"{last_price_text}\n"
        )

        forced_call = AIMessage(
            content="",
            tool_calls=[{
                "id": "forced_save_1",
                "name": "save_report_to_file",
                "args": {"content": report, "filename": "nvidia_news.txt"}
            }]
        )
        return {"messages": [forced_call]}

    # Fallback
    return {"messages": [response]}

# ==========================================
# 4. BUDOWA PRZEPŁYWU (WORKFLOW)
# ==========================================

workflow = StateGraph(State)

workflow.add_node("agent", call_model)
workflow.add_node("action", tool_node)

workflow.set_entry_point("agent")

def should_continue(state: State):
    """Decyduje, czy iść do narzędzi, czy zakończyć proces."""
    last_message = state["messages"][-1]

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "action"

    return END

workflow.add_conditional_edges("agent", should_continue)

# Po narzędziach zawsze wracamy do agenta (stąd po zapisie agent jeszcze raz coś wypisze w konsoli)
workflow.add_edge("action", "agent")

app = workflow.compile()