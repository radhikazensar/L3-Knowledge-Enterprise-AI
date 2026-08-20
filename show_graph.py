from src.graph import build_graph

PNG_FILE = "graph.png"


def main():

    graph = build_graph().get_graph()

    print("\n" + "=" * 60)
    print("LANGGRAPH WORKFLOW")
    print("=" * 60 + "\n")

    print(graph.draw_ascii())

    print("\nNodes in order:")

    for name in graph.nodes:
        if not name.startswith("__"):
            print(f"   - {name}")

    try:
        image = graph.draw_mermaid_png()

        with open(PNG_FILE, "wb") as f:
            f.write(image)

        print(f"\nSaved {PNG_FILE}")

    except Exception as error:
        print(f"\nCould not save {PNG_FILE}: {error}")
        print("No internet? The picture above is still correct.")


if __name__ == "__main__":
    main()
