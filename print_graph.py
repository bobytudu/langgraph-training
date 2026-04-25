def saveGraph(app, path: str):
    try:
        graph_png = app.get_graph().draw_mermaid_png()
        with open(path, "wb") as f:
            f.write(graph_png)
        print(f"\nGraph saved as '{path}'")
    except Exception as e:
        print(f"\nCould not save graph as PNG: {e}")
