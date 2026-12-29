#!/usr/bin/env python3
"""Testes do boletins-gate.py: cada erro é plantado e precisa reprovar.

Rodar: python3 scripts/test-boletins-gate.py
"""
import importlib.util
import tempfile
import unittest
from datetime import date
from pathlib import Path

spec = importlib.util.spec_from_file_location("gate", Path(__file__).with_name("boletins-gate.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

NEWEST = date(2026, 12, 28)
# HTML no formato do minify do Hugo: atributos sem aspas, </p> e </li> omitidos.
FRONT = ("<div class=bol-root><section class=bol-hoje><h2 class=bol-kicker>Hoje em 5 minutos</h2>"
         "<ol class=bol-hoje-list><li><span class=bol-src>{src}</span> "
         "<a href=/boletins/concursos/{day}/>{item}</a></ol></section>"
         "<article class=bol-module><h2 class=bol-title><a href=/x/>Concursos →</a></h2>"
         "<p class=bol-deck>{deck}</article></div>")


def codes(front=None, edition=None):
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp)
        (site / "boletins/concursos/2026-12-28").mkdir(parents=True)
        values = {"src": "Concursos", "day": "2026-12-28", "item": "Edital publicado", "deck": "Frase"}
        values.update(front or {})
        (site / "boletins/index.html").write_text(FRONT.format(**values), encoding="utf-8")
        (site / "boletins/concursos/2026-12-28/index.html").write_text(
            edition or "<p>Texto <a href=https://x.test>1</a><pre><code>f(**kwargs)</code></pre>",
            encoding="utf-8")
        return [code for code, _, _ in gate.check_site(site, NEWEST)]


class Site(unittest.TestCase):
    def test_limpo_passa(self):
        self.assertEqual(codes(), [])

    def test_asterisco_literal(self):
        self.assertIn("RAW_BOLD", codes(front={"item": "**Edital publicado**"}))

    def test_link_markdown_literal_na_edicao(self):
        self.assertEqual(codes(edition="<p class=bol-why>Fato. [1](https://x.test/a)"), ["RAW_LINK"])

    def test_preposicao(self):
        self.assertIn("PREPOSITION", codes(front={"src": "de Concursos"}))

    def test_item_antigo(self):
        self.assertIn("TOP_OLD", codes(front={"day": "2026-12-01"}))

    def test_item_vencido(self):
        self.assertIn("TOP_EXPIRED", codes(front={"item": "Bônus válido por poucas horas"}))

    def test_destaque_vencido_sem_fechar_p(self):
        self.assertIn("TOP_EXPIRED", codes(front={"deck": "Oferta só até amanhã"}))


class Content(unittest.TestCase):
    def test_edicao_incompleta_e_exclamacao_so_avisam(self):
        with tempfile.TemporaryDirectory() as tmp:
            blog = Path(tmp)
            (blog / "content/boletins/concursos").mkdir(parents=True)
            (blog / "content/boletins/concursos/2026-12-28.md").write_text(
                "## Em resumo\n- **150 vagas!** [1](https://x.test)\n\n## Itens\n", encoding="utf-8")
            self.assertEqual([c for c, _, _ in gate.check_content(blog)], ["INCOMPLETE", "STYLE"])


if __name__ == "__main__":
    unittest.main()
