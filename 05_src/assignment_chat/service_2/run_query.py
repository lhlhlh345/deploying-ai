from semantic_service import query_csv_semantic

def main():
    print("Service 2 (Semantic CSV Search) interactive test")
    print("Type a question and press Enter. Type 'exit' to quit.\n")

    while True:
        q = input("Q> ").strip()
        if not q:
            continue
        if q.lower() in {"exit", "quit"}:
            break
        print()
        print(query_csv_semantic(q))
        print("\n" + "-" * 70 + "\n")

if __name__ == "__main__":
    main()