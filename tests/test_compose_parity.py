"""Composição (hospedeira confirmada + sufixos): exemplos e paridade entre o pacote Python e o site.

  python3 -m pytest tests/test_compose_parity.py
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from corbo_tokenizer.compose import compose  # noqa: E402

INV = json.loads((ROOT / "docs/data/tokenizer-v6-site.json").read_text(encoding="utf-8"))
MODEL = INV["composition"]
HTML = ROOT / "docs/tokenizer.html"
EXTRA = ["itaidukare", "joruduwawo", "itaidukarewo", "bokwadowu", "pemegarewuge", "xyz", "boe", "kogudo", "pegamode",
         "tudugarege", "fariseudoge"]


class Examples(unittest.TestCase):
    def test_expected(self):
        # análises esperadas por FFG (15/12/2026)
        self.assertEqual(compose("itaidukare", MODEL)["morph"], "i=aidu-ka=re")
        self.assertEqual(compose("joruduwawo", MODEL)["morph"], "joruduwa=wo")
        self.assertIsNone(compose("xyz", MODEL))
        # 31/12/2026: lema do CoNLL-U como hospedeira; sufixo com análise (mode = modu=re)
        self.assertEqual(compose("kogudo", MODEL)["morph"], "kogu-do")
        self.assertEqual(compose("pegamode", MODEL)["morph"], "pega-modu=re")


class PythonVsSite(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node não instalado")
    def test_same_proposals(self):
        m = re.search(r"/\* BEGIN_COMPOSE[^\n]*\n(.*?)/\* END_COMPOSE \*/", HTML.read_text(encoding="utf-8"), re.S)
        self.assertIsNotNone(m, "BEGIN_COMPOSE/END_COMPOSE não encontrados em docs/tokenizer.html")
        words = sorted(INV["forms"]) + EXTRA
        js = (m.group(1) + "\nconst fs=require('fs');const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));"
              "process.stdout.write(JSON.stringify(d.words.map(w=>{const r=corboCompose(w,d.model);return r?r.morph:null;})));")
        with tempfile.TemporaryDirectory() as tmp:
            src, data = Path(tmp) / "c.js", Path(tmp) / "d.json"
            src.write_text(js, encoding="utf-8")
            data.write_text(json.dumps({"words": words, "model": MODEL}, ensure_ascii=False), encoding="utf-8")
            out = json.loads(subprocess.run(["node", str(src), str(data)], capture_output=True, text=True,
                                            check=True).stdout)
        py = [(compose(w, MODEL) or {}).get("morph") for w in words]
        diffs = [(w, a, b) for w, a, b in zip(words, py, out) if a != b]
        self.assertEqual(diffs[:5], [], f"{len(diffs)} formas com propostas diferentes entre o site e o pacote")


if __name__ == "__main__":
    unittest.main()
