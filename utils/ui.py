def ask_yes_no(q: str) -> bool:
    while True:
        a = input(f"{q} (y/n): ").strip().lower()
        if a in {"y", "yes"}:
            return True
        if a in {"n", "no"}:
            return False
        print("Please type y or n")


def print_header():
    print("=" * 60)
    print(" Laravel Full CRUD Scaffold Generator")
    print("=" * 60)