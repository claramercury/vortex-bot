import os
from langchain_core.messages import HumanMessage
from core.graph import vortex_graph

# Try to run the graph and see routing in action
def run_test():
    messages = [
        "Hola, ¿cómo estás?",
        "Necesito que revises mi código buscando fallos de seguridad.",
        "Aconséjame sobre qué base de datos usar, si PostgreSQL o MongoDB para mi nuevo juego."
    ]
    
    for msg in messages:
        print(f"\n--- Probando mensaje: '{msg}' ---")
        try:
            initial_state = {
                "messages": [HumanMessage(content=msg)],
                "context": {"target_agent": "auto"}
            }
            # Instead of invoking the full graph which requires actual API keys, 
            # we'll just test the router node
            from core.router import router_node
            decision = router_node(initial_state)
            print(f"Decisión del Router: {decision}")
        except Exception as e:
            print(f"Error procesando: {e}")

if __name__ == "__main__":
    run_test()
