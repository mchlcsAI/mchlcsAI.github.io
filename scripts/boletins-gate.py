#!/usr/bin/env python3
"""boletins-gate.py — confere o que o leitor vê nos boletins do site já buildado.

Uso:
  boletins-gate.py --blog <dir> --site <public>

Erros (saída 1, o deploy para e o site antigo continua no ar):
  RAW_BOLD      "**" literal no texto de uma página de boletim ou do briefing.
  RAW_LINK      link markdown "[3](https://...)" literal no texto.
  PREPOSITION   título ou rótulo começando em "de " ("de Concursos").
  TOP_OLD       item de "Hoje em 5 minutos" com mais de 7 dias em relação à edição mais nova.
  TOP_EXPIRED   item de topo ou destaque da capa com prazo relativo ("poucas horas").
  NO_FRONT      capa /boletins/ ausente ou sem nenhuma página para conferir.

Avisos (não param o deploy):
  INCOMPLETE    edição mais nova de uma série sem nenhum "Por que importa".
  STYLE         frase do "Em resumo" da edição mais nova com ponto de exclamação.

Separado do blog-nav-check.py porque aquele é cópia de um script do vault e um
teste de lá reprova se as duas divergirem.
"""
import argparse
import re
import sys
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path

RAW_BOLD = re.compile(r"\*\*(?=\S)|(?<=\S)\*\*")
RAW_LINK = re.compile(r"\[\d+\]\(https?://")
PREPOSITION = re.compile(r"^(de|da|do) ")
# Mesma regra de layouts/boletins/list.html ($prazo). Mudou lá, muda aqui.
DEADLINE = re.compile(
    r"(?i)poucas horas|últimas horas|(só|até|termina|acaba|encerra)m? (hoje|amanhã)"
    r"|até [àa]s \d{1,2}h|termina \d{1,2}h")
EDITION = re.compile(r"(\d{4}-\d{2}-\d{2})")
MAX_AGE = timedelta(days=7)

# Elementos cujo texto não é lido como prosa.
SKIP = {"script", "style", "code", "pre", "template"}
# Tags que encerram um <p> quando o minificador omite o </p>.
CLOSES_P = {"p", "ul", "ol", "li", "div", "article", "section", "nav", "h1", "h2", "h3",
            "header", "footer", "aside"}
LABEL_CLASSES = {"bol-title", "bol-src", "bol-eyebrow"}
VOID = {"br", "img", "meta", "link", "input", "hr", "source", "wbr"}


class Page(HTMLParser):
    """Coleta o texto visível, os rótulos, os itens do topo e os destaques.

    Por que HTMLParser: o minify do Hugo tira aspas de atributo e </p>, </li>.
    """

    def __init__(self):
        super().__init__()
        self.text = []
        self.labels = []
        self.top = []  # [href, texto]
        self.decks = []
        self._skip = 0
        self._label = None  # [tag, partes, profundidade]
        self._top_section = False
        self._link = None
        self._deck = None

    def _close_deck(self):
        if self._deck is not None:
            self.decks.append("".join(self._deck).strip())
            self._deck = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        if tag in SKIP:
            self._skip += 1
        if tag in CLOSES_P:
            self._close_deck()
        if tag == "p" and "bol-deck" in classes:
            self._deck = []
        if tag == "section" and "bol-hoje" in classes:
            self._top_section = True
        if tag == "a" and self._top_section:
            self._link = [a.get("href") or "", ""]
            self.top.append(self._link)
        if self._label is None and classes & LABEL_CLASSES:
            self._label = [tag, [], 1]
        elif self._label is not None and tag == self._label[0] and tag not in VOID:
            self._label[2] += 1

    def handle_endtag(self, tag):
        if tag in SKIP and self._skip:
            self._skip -= 1
        if tag in CLOSES_P:
            self._close_deck()
        if tag == "section":
            self._top_section = False
        if tag == "a":
            self._link = None
        if self._label is not None and tag == self._label[0]:
            self._label[2] -= 1
            if self._label[2] == 0:
                self.labels.append("".join(self._label[1]).strip())
                self._label = None

    def handle_data(self, data):
        if self._skip:
            return
        self.text.append(data)
        if self._label is not None:
            self._label[1].append(data)
        if self._link is not None:
            self._link[1] += data
        if self._deck is not None:
            self._deck.append(data)


def parse(html: str) -> Page:
    p = Page()
    p.feed(html)
    p.close()
    p._close_deck()
    return p


def editions(blog: Path) -> dict[str, list[Path]]:
    out = {}
    for section in sorted((blog / "content/boletins").iterdir()):
        if section.is_dir():
            files = sorted(f for f in section.glob("*.md") if EDITION.fullmatch(f.stem))
            if files:
                out[section.name] = files
    return out


def check_site(site: Path, newest: date) -> list[tuple[str, str, str]]:
    errors = []
    pages = sorted((site / "boletins").rglob("index.html")) + sorted((site / "briefing").rglob("index.html"))
    front = site / "boletins/index.html"
    if not front.is_file():
        return [("NO_FRONT", "boletins/index.html", "capa não foi gerada")]
    for path in pages:
        page = parse(path.read_text(encoding="utf-8"))
        where = path.relative_to(site).as_posix()
        text = " ".join(page.text)
        for code, pattern in (("RAW_BOLD", RAW_BOLD), ("RAW_LINK", RAW_LINK)):
            m = pattern.search(text)
            if m:
                trecho = " ".join(text[max(0, m.start() - 40):m.end() + 40].split())
                errors.append((code, where, trecho))
        for label in page.labels:
            if PREPOSITION.match(label):
                errors.append(("PREPOSITION", where, label[:80]))
        if path != front:
            continue
        for href, label in page.top:
            found = EDITION.search(href)
            if found and newest - date.fromisoformat(found.group(1)) >= MAX_AGE:
                errors.append(("TOP_OLD", where, href))
        for line in [label for _, label in page.top] + page.decks:
            if DEADLINE.search(line):
                errors.append(("TOP_EXPIRED", where, line[:80]))
    return errors


def check_content(blog: Path) -> list[tuple[str, str, str]]:
    warnings = []
    for files in editions(blog).values():
        newest = files[-1]
        where = newest.relative_to(blog).as_posix()
        text = newest.read_text(encoding="utf-8")
        if "## Em resumo" not in text:
            continue
        if not re.search(r"(?m)^Por que importa:", text):
            warnings.append(("INCOMPLETE", where, "edição sem nenhum 'Por que importa'"))
        resumo = text.split("## Em resumo", 1)[1].split("\n## ", 1)[0]
        for line in re.findall(r"(?m)^- (.+)$", resumo):
            frase = re.sub(r"(\s*\[\d+\](\([^)\s]*\))?)+\s*$", "", line)
            if "!" in frase:
                warnings.append(("STYLE", where, frase.replace("**", "")[:80]))
    return warnings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--blog", required=True, type=Path)
    ap.add_argument("--site", required=True, type=Path, help="pasta public/ já buildada")
    a = ap.parse_args()
    if not (a.blog / "content/boletins").is_dir() or not a.site.is_dir():
        print("uso inválido: --blog e --site precisam existir", file=sys.stderr)
        return 2
    all_files = [f for files in editions(a.blog).values() for f in files]
    if not all_files:
        print("nenhuma edição em content/boletins", file=sys.stderr)
        return 2
    newest = max(date.fromisoformat(f.stem) for f in all_files)
    errors = check_site(a.site, newest)
    warnings = check_content(a.blog)
    # Formato de anotação do GitHub Actions: aparece no resumo do run.
    for code, where, detail in warnings:
        print(f"::warning::{code} {where}: {detail}")
    for code, where, detail in errors:
        print(f"::error::{code} {where}: {detail}")
    print(f"boletins-gate: {len(errors)} erro(s), {len(warnings)} aviso(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
