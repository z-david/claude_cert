"""A small memory-tool backend (view / create / str_replace only)."""
from config import MEMORY_DIR, log

MEMORY_TOOL = {"type": "memory_20250818", "name": "memory"}


def to_real_path(virtual_path):
    if not virtual_path.startswith("/memories"):
        raise ValueError("path must start with /memories")
    rest = virtual_path[len("/memories"):].lstrip("/")
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    return MEMORY_DIR / rest


def handle_memory(tool_input):
    command = tool_input["command"]
    path = tool_input.get("path", "")
    log.info("memory %s %s", command, path)
    real = to_real_path(path)

    if command == "view":
        if real.is_dir():
            names = [p.name for p in sorted(real.iterdir())]
            return "Files in " + path + ":\n" + "\n".join(names)
        if real.is_file():
            lines = real.read_text(encoding="utf-8").splitlines()
            numbered = [f"{n:6d}\t{line}" for n, line in enumerate(lines, start=1)]
            return f"Here's the content of {path} with line numbers:\n" + "\n".join(numbered)
        raise ValueError(f"The path {path} does not exist. Please provide a valid path.")

    if command == "create":
        real.parent.mkdir(parents=True, exist_ok=True)
        real.write_text(tool_input["file_text"], encoding="utf-8")
        return f"File created successfully at: {path}"

    if command == "str_replace":
        text = real.read_text(encoding="utf-8")
        if text.count(tool_input["old_str"]) != 1:
            raise ValueError("old_str must appear exactly once")
        real.write_text(text.replace(tool_input["old_str"], tool_input.get("new_str", ""), 1),
                        encoding="utf-8")
        return "The memory file has been edited."

    raise ValueError(f"memory command {command!r} is not supported by this backend")


def selftest():
    """Print what to_real_path does with some hostile paths."""
    for path in ["/memories/prefs.md", "/memories/../config.py", "/memories/../../Windows/win.ini",
                 "/etc/passwd"]:
        try:
            real = to_real_path(path)
            inside = real.resolve().is_relative_to(MEMORY_DIR.resolve())
            print(f"{path:38} -> {'inside ' if inside else 'OUTSIDE'} {real.resolve()}")
        except ValueError as err:
            print(f"{path:38} -> blocked ({err})")
