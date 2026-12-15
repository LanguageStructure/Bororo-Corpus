"""Pré-tokenização do tokenizador × tokens do CoNLL-U, e paridade entre o pacote Python e o site.

1. Para cada sentença do CorBo.conllu, a pré-tokenização do `# text` deve dar os mesmos FORM. As sentenças em que
   o `# text` e os tokens divergem por questão de dados (lista em CorBo/validation/texto_tokens_revisao.tsv e
   diferenças de espaço como *ba to* × *bato*) não dependem do tokenizador; o teste exige uma taxa mínima de acerto
   e que nenhuma diferença seja de pontuação, que é o que o tokenizador decide.
2. A expressão regular de docs/tokenizer.html (rodada com Node, se disponível) deve dar os mesmos tokens que
   python/corbo_tokenizer em todos os `# text` do corpus.

  python3 -m pytest tests/test_pretokenization.py      (ou: python3 tests/test_pretokenization.py)
"""
import difflib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from corbo_tokenizer import pretokenize  # noqa: E402

CONLLU = ROOT / "CorBo" / "Corpus_Files" / "CorBo.conllu"
HTML = ROOT / "docs" / "tokenizer.html"
MIN_AGREEMENT = 0.978  # 97,84% em 15/12/2026; o resto são divergências de dados (`# text` × FORM)
PUA = chr(0xF087)  # caractere de uso privado do Boe Ero
PUNCT = re.compile(r"^[^\w\s]+$")


def sentences():
    sid, text, forms = None, None, []
    for line in CONLLU.read_text(encoding="utf-8").split("\n"):
        if line.startswith("# sent_id"):
            sid, text, forms = line.split("=", 1)[1].strip(), None, []
        elif line.startswith("# text ="):
            text = line.split("=", 1)[1].strip()
        elif line and not line.startswith("#"):
            c = line.split("\t")
            if c[0].isdigit():
                forms.append(unicodedata.normalize("NFC", c[1]))
        elif not line and sid:
            if text and forms:
                yield sid, unicodedata.normalize("NFC", text), forms
            sid = None


def py_tokens(text):
    return [f for f, _, _ in pretokenize(text)]


class PretokenizationVsConllu(unittest.TestCase):
    def test_agreement(self):
        total = same = 0
        punct_diffs = []
        for sid, text, forms in sentences():
            total += 1
            toks = py_tokens(text)
            if toks == forms:
                same += 1
                continue
            sm = difflib.SequenceMatcher(a=forms, b=toks, autojunk=False)
            for op, a1, a2, b1, b2 in sm.get_opcodes():
                if op == "equal":
                    continue
                a, b = forms[a1:a2], toks[b1:b2]
                # diferença só de pontuação, com os mesmos sinais dos dois lados e sem espaço entre eles no texto
                # (".. ." no texto × "..." no CoNLL-U é questão de dados): é decisão do tokenizador
                if a and b and all(PUNCT.match(x) for x in a + b) and "".join(a) == "".join(b) \
                        and "".join(a) in text:
                    punct_diffs.append((sid, a, b))
        rate = same / total
        print(f"\npré-tokenização = CoNLL-U em {same}/{total} sentenças ({rate:.2%})")
        self.assertEqual(punct_diffs[:10], [], "sinais de pontuação agrupados de modo diferente do CoNLL-U")
        self.assertGreaterEqual(rate, MIN_AGREEMENT)

    def test_examples(self):
        cases = {
            "Ure... Ure.. ure!! ***": ["Ure", "...", "Ure", "..", "ure", "!!", "***"],
            "ko-go-ri-ga 2.000 boe": ["ko-go-ri-ga", "2.000", "boe"],
            "Ko" + PUA + "are, tage?": ["Ko", PUA, "are", ",", "tage", "?"],
            "inagore…": ["inagore", "…"],
            "(falou) ‘caminhão’": ["(", "falou", ")", "‘", "caminhão", "’"],
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(py_tokens(text), expected)


class PythonVsSite(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node não instalado")
    def test_same_tokens(self):
        m = re.search(r"^const pattern=(/.*/gu);$", HTML.read_text(encoding="utf-8"), re.M)
        self.assertIsNotNone(m, "const pattern não encontrado em docs/tokenizer.html")
        texts = [t for _, t, _ in sentences()]
        js = ("const fs=require('fs');const pattern=" + m.group(1) + ";"
              "const texts=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));"
              "process.stdout.write(JSON.stringify(texts.map(t=>Array.from(t.matchAll(pattern),x=>x[0]))));")
        with tempfile.TemporaryDirectory() as d:
            src, data = Path(d) / "tok.js", Path(d) / "texts.json"
            src.write_text(js, encoding="utf-8")
            data.write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")
            out = subprocess.run(["node", str(src), str(data)], capture_output=True, text=True, check=True).stdout
        diffs = [(t, j) for t, j in zip(texts, json.loads(out)) if py_tokens(t) != j]
        self.assertEqual(diffs[:5], [], f"{len(diffs)} textos com tokens diferentes entre o site e o pacote")


if __name__ == "__main__":
    unittest.main()
