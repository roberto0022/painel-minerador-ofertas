from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
HTML_FILE = ROOT / "index.html"


class ScriptExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.in_script = False
        self.scripts = []
        self.current = []
        self.inline_handlers = []

    def handle_starttag(self, tag, attrs):
        for name, _ in attrs:
            if name and name.lower().startswith("on"):
                self.inline_handlers.append((tag, name))
        if tag.lower() == "script":
            self.in_script = True
            self.current = []

    def handle_endtag(self, tag):
        if tag.lower() == "script" and self.in_script:
            self.scripts.append("".join(self.current))
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self.current.append(data)


def main():
    parser = ScriptExtractor()
    parser.feed(HTML_FILE.read_text(encoding="utf-8"))
    if parser.inline_handlers:
        details = ", ".join(f"{tag}[{attr}]" for tag, attr in parser.inline_handlers)
        raise SystemExit(f"Inline event handlers are forbidden: {details}")
    if not parser.scripts:
        raise SystemExit("No inline JavaScript found to validate.")

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as js:
        js.write("\n".join(parser.scripts))
        js.flush()
        result = subprocess.run(["node", "--check", js.name], check=False)
        if result.returncode:
            raise SystemExit(result.returncode)
    print(f"Frontend OK: {len(parser.scripts)} script block(s), no inline event handlers.")


if __name__ == "__main__":
    main()
