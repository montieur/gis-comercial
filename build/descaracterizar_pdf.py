"""Tira a marca da empresa do rodapé dos relatórios PDF do CONIAPE ("<marca> / CONIAPE · …" → "CONIAPE · …").

Uso:  python -I descaracterizar_pdf.py <pdf> [<pdf> …]   (regrava cada arquivo no lugar)
Também usado por build_data.py ao copiar os relatórios para o site.

Os PDFs (jsPDF) têm o conteúdo sem compressão: o prefixo sai de dentro da string do texto e o mesmo número de
espaços entra no fim dela. O arquivo mantém o tamanho exato, então a tabela xref continua válida.
"""
import re, sys
from pathlib import Path

NOME = bytes.fromhex("54454367656f")   # nome da marca no rodapé (em hex para não aparecer escrito no código)
MARCA = re.compile(rb"\(" + NOME + rb"(?: /| \xb7)? ([^()]*)\)")


def descaracterizar(origem, destino=None):
    """Grava em destino (padrão: o próprio arquivo). Devolve quantas trocas fez."""
    dados = Path(origem).read_bytes()
    novo, n = MARCA.subn(lambda m: b"(" + m.group(1) + b" " * (len(m.group(0)) - len(m.group(1)) - 2) + b")", dados)
    assert len(novo) == len(dados)
    Path(destino or origem).write_bytes(novo)
    return n


if __name__ == "__main__":
    for arq in sys.argv[1:]:
        print(Path(arq).name, descaracterizar(arq), "troca(s)")
