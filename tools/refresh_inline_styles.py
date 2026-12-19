"""Refresh the release HTML's atomic critical CSS from the editable source sheets."""
from argparse import ArgumentParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BEGIN = "<!-- BEGIN GENERATED SKYGLIDE CSS -->"
END = "<!-- END GENERATED SKYGLIDE CSS -->"
# Same cascade as the previous four link elements; all paths are relative to the page.
SHEETS = ("site.css", "workbench.a7329725.css", "motion.css", "operator-desk.70259cee.css")


def regenerated(html: str) -> str:
    if html.count(BEGIN) != 1 or html.count(END) != 1:
        raise ValueError("Expected one pair of generated stylesheet delimiters.")
    before, rest = html.split(BEGIN, 1)
    _, after = rest.split(END, 1)
    chunks = []
    for name in SHEETS:
        css = (ROOT / name).read_text(encoding="utf-8").rstrip("\n")
        folded = css.lower()
        if any(token in folded for token in ("</style", "@import", "@charset")):
            raise ValueError(f"{name} is not a self-contained inline-ready stylesheet.")
        chunks.append(f"/* Source: {name} */\n{css}")
    inline = "\n\n".join(chunks)
    return f'{before}{BEGIN}\n<style id="skyglide-critical-css">\n{inline}\n</style>\n{END}{after}'


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail rather than writing if HTML is stale")
    args = parser.parse_args()
    page = ROOT / "index.html"
    current = page.read_text(encoding="utf-8")
    updated = regenerated(current)
    if args.check:
        if current != updated:
            parser.exit(1, "Inline CSS is stale. Run python tools/refresh_inline_styles.py.\n")
        print("Inline CSS is current.")
    else:
        page.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
