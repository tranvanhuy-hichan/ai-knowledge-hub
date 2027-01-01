def block(label: str, content: str) -> str:
    """Wraps text of a document so that it cannot close its own block."""
    safe = content.replace("<", "‹").replace(">", "›")
    return f'<tai_lieu ten="{label}">\n{safe}\n</tai_lieu>'
