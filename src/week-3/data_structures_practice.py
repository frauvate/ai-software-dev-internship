# data_structures_practice.py
"""Practice core data structures with a small AI model catalog."""

# A list of dictionaries. Each release date is a tuple: (year, month, day).
MODELS = [
    {"id": "claude-fable-5", "provider": "Anthropic", "date": (2026, 6, 9)},
    {"id": "claude-sonnet-5", "provider": "Anthropic", "date": (2026, 6, 30)},
    {"id": "claude-opus-5", "provider": "Anthropic", "date": (2026, 7, 24)},
    {"id": "gpt-5.6-sol", "provider": "OpenAI", "date": (2026, 7, 9)},
    {"id": "gpt-5.6-terra", "provider": "OpenAI", "date": (2026, 7, 9)},
    {"id": "gpt-5.6-luna", "provider": "OpenAI", "date": (2026, 7, 9)},
]


def group_by_provider(models):
    """Return a dictionary that maps each provider to a list of model IDs."""
    groups = {}
    for model in models:
        groups.setdefault(model["provider"], []).append(model["id"])
    return groups


def released_in(models, year, month):
    """Return the IDs of the models released in the given month."""
    return [
        model["id"]
        for model in models
        if model["date"][:2] == (year, month)
    ]


def find_newest(models):
    """Return the model with the latest release date."""
    return max(models, key=lambda model: model["date"])


def main():
    """Run the practice examples."""
    print("--- Models by provider ---")
    for provider, model_ids in group_by_provider(MODELS).items():
        print(f"{provider}: {', '.join(model_ids)}")

    print("\n--- Released in July 2026 ---")
    print(released_in(MODELS, 2026, 7))

    print("\n--- Newest model ---")
    newest = find_newest(MODELS)
    year, month, day = newest["date"]  # Tuple unpacking
    print(f"{newest['id']} ({year}-{month:02d}-{day:02d})")

    print("\n--- Set operations on weekly topics ---")
    week_2 = {"functions", "loops", "modules"}
    week_3 = {"functions", "files", "exceptions"}
    print(f"Both weeks: {sorted(week_2 & week_3)}")
    print(f"New in week 3: {sorted(week_3 - week_2)}")
    print(f"All topics: {sorted(week_2 | week_3)}")


if __name__ == "__main__":
    main()
