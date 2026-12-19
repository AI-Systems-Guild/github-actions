"""Small package used to validate the reusable Python workflow."""


def greeting(name: str) -> str:
    """Return a greeting for a non-empty name."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("name must not be empty")
    return f"Hello, {clean_name}!"
