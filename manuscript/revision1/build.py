"""
Build the highlighted and clean versions of the revised manuscript (and the
response letter) from one Markdown source.

Markup in the source:
  ⟦R4|text⟧   new or changed text, coloured by reviewer in the highlighted copy
  ⟪R4|label⟫  small reviewer tag, highlighted copy only
Usage: python3 build.py manuscript   |   python3 build.py letter
"""
import re, sys, zipfile, shutil, subprocess
from pathlib import Path

HERE = Path(__file__).parent
COLOURS = {"R1": "2E7D32", "R2": "6A1B9A", "R3": "B35C00", "R4": "C62828"}
SPAN = re.compile(r"⟦(R\d)\|(.*?)⟧", re.S)
TAG = re.compile(r"\s?⟪(R\d)\|(.*?)⟫")


def convert(src, mode):
    if mode == "hl":
        src = SPAN.sub(lambda m: f'[{m.group(2)}]{{custom-style="Rev{m.group(1)}"}}', src)
        src = TAG.sub(lambda m: f' [\\[{m.group(2)}\\]]{{custom-style="Tag{m.group(1)}"}}', src)
    else:
        src = re.sub(r"<!--HLONLY-->.*?<!--/HLONLY-->", "", src, flags=re.S)
        src = SPAN.sub(lambda m: m.group(2), src)
        src = TAG.sub("", src)
    assert "⟦" not in src and "⟪" not in src, "unbalanced markup"
    return src


def make_reference():
    ref = HERE / "ref.docx"
    shutil.copy(HERE / "ref_default.docx", ref)
    z = zipfile.ZipFile(ref)
    files = {n: z.read(n) for n in z.namelist()}
    z.close()
    s = files["word/styles.xml"].decode()
    s = re.sub(r'<w:color [^>]*/>', '<w:color w:val="000000"/>', s)
    s = re.sub(r'<w:rFonts [^>]*/>', '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
               'w:eastAsia="Times New Roman" w:cs="Times New Roman"/>', s)
    s = s.replace('w:asciiTheme="minorHAnsi"', '').replace('w:hAnsiTheme="minorHAnsi"', '')
    # body size 11 pt, 1.5 line spacing, justified body text
    s = re.sub(r'<w:sz w:val="24"\s*/>', '<w:sz w:val="22"/>', s, count=1)
    s = re.sub(r'(<w:style w:type="paragraph" w:styleId="BodyText">.*?)<w:spacing w:before="180" w:after="180" />',
               r'\1<w:spacing w:before="0" w:after="120" w:line="300" w:lineRule="auto"/><w:jc w:val="both"/>',
               s, count=1, flags=re.S)
    # table cells: 9 pt, single spacing, left aligned, narrow margins
    s = re.sub(r'(<w:style w:type="paragraph" w:customStyle="1" w:styleId="Compact">.*?)<w:pPr>.*?</w:pPr>',
               r'\1<w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>',
               s, count=1, flags=re.S)
    s = re.sub(r'(<w:style w:type="table" w:default="1" w:styleId="Table">.*?<w:qFormat />\s*)(<w:tblPr>)',
               r'\1<w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>\2', s, count=1, flags=re.S)
    s = s.replace('<w:left w:w="108" w:type="dxa" />', '<w:left w:w="57" w:type="dxa" />')
    s = s.replace('<w:right w:w="108" w:type="dxa" />', '<w:right w:w="57" w:type="dxa" />')
    files["word/styles.xml"] = s.encode()
    with zipfile.ZipFile(ref, "w", zipfile.ZIP_DEFLATED) as out:
        for n, b in files.items():
            out.writestr(n, b)
    return ref


def postprocess(docx, line_numbers=True):
    z = zipfile.ZipFile(docx)
    files = {n: z.read(n) for n in z.namelist()}
    z.close()
    s = files["word/styles.xml"].decode()
    for r, col in COLOURS.items():
        for kind, extra in (("Rev", ""), ("Tag", '<w:b/><w:sz w:val="16"/>')):
            sid = f"{kind}{r}"
            s = re.sub(rf'(<w:style w:type="character"[^>]*w:styleId="{sid}">.*?)(</w:style>)',
                       lambda m: m.group(1) + f'<w:rPr>{extra}<w:color w:val="{col}"/></w:rPr>' + m.group(2),
                       s, count=1, flags=re.S)
    # headings and captions stay black; tables get a light top/bottom rule
    files["word/styles.xml"] = s.encode()
    d = files["word/document.xml"].decode()
    sect = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1418" w:right="1418" w:bottom="1418" w:left="1418" w:header="709" w:footer="709" w:gutter="0"/>'
            + ('<w:lnNumType w:countBy="1" w:distance="283" w:restart="continuous"/>' if line_numbers else '')
            + '</w:sectPr>')
    d = re.sub(r"<w:sectPr\s*/>", sect, d)
    files["word/document.xml"] = d.encode()
    ct = files["[Content_Types].xml"].decode()
    if 'Extension="png"' not in ct:
        ct = ct.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
    files["[Content_Types].xml"] = ct.encode()
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as out:
        for n, b in files.items():
            if not n.endswith("/"):
                out.writestr(n, b)


def build(name, parts, out_stem, line_numbers=True, modes=("hl", "clean")):
    ref = make_reference()
    src = "\n\n".join((HERE / p).read_text() for p in parts)
    outs = []
    for mode in modes:
        md = HERE / f"_{out_stem}_{mode}.md"
        md.write_text(convert(src, mode))
        docx = HERE / f"{out_stem}_{'highlighted' if mode == 'hl' else 'clean'}.docx"
        subprocess.run(["pandoc", str(md), "-f", "markdown+tex_math_dollars+pipe_tables+grid_tables",
                        "-t", "docx", "--reference-doc", str(ref), "--resource-path", str(HERE),
                        "-o", str(docx)], check=True)
        postprocess(docx, line_numbers)
        outs.append(docx)
    return outs


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "manuscript":
        print(build("manuscript", ["ms1.md", "ms2.md", "ms3.md"], "MLST-105986_R1_manuscript"))
    elif what == "letter":
        print(build("letter", ["letter.md"], "MLST-105986_R1_response", line_numbers=False, modes=("hl",)))
