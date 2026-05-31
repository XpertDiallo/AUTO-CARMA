from __future__ import annotations

import json
import re
from pathlib import Path


DOC_PATH = Path(
    r"C:\Users\Lenovo\Desktop\NOUVEAU BUREAU_SAZ ordi\Atlas Formation\Partager 5 MODULE III  ASSURANCE AUTOMOBILE.doc"
)
OUT_RAW = Path("module_iii_doc_binary_strings.txt")
OUT_MD = Path("module_iii_doc_content_outline.md")


def printable_score(text: str) -> float:
    if not text:
        return 0
    good = sum(ch.isprintable() or ch in "\n\r\t" for ch in text)
    french = sum(ch.lower() in "abcdefghijklmnopqrstuvwxyzàâäçéèêëîïôöùûüÿœæ0123456789 .,:;!?'-()/%" for ch in text)
    return (good + french) / (2 * len(text))


def extract_asciiish(data: bytes, min_len: int = 5) -> list[str]:
    chunks: list[str] = []
    current = bytearray()
    for b in data:
        if b in (9, 10, 13) or 32 <= b <= 126 or 160 <= b <= 255:
            current.append(b)
        else:
            if len(current) >= min_len:
                chunks.append(current.decode("latin-1", errors="ignore"))
            current.clear()
    if len(current) >= min_len:
        chunks.append(current.decode("latin-1", errors="ignore"))
    return chunks


def extract_utf16le(data: bytes, min_len: int = 4) -> list[str]:
    chunks: list[str] = []
    current = bytearray()
    for i in range(0, len(data) - 1, 2):
        pair = data[i : i + 2]
        code = pair[0] | (pair[1] << 8)
        if code in (9, 10, 13) or 32 <= code <= 0x024F or code in (0x2019, 0x2013, 0x2026):
            current.extend(pair)
        else:
            if len(current) >= min_len * 2:
                text = current.decode("utf-16le", errors="ignore")
                if printable_score(text) > 0.75:
                    chunks.append(text)
            current.clear()
    if len(current) >= min_len * 2:
        text = current.decode("utf-16le", errors="ignore")
        if printable_score(text) > 0.75:
            chunks.append(text)
    return chunks


def clean_line(line: str) -> str:
    line = line.replace("\x00", "")
    line = line.replace("\xa0", " ")
    line = re.sub(r"[ \t]+", " ", line)
    return line.strip()


def meaningful_lines(chunks: list[str]) -> list[str]:
    seen = set()
    lines: list[str] = []
    noise_patterns = [
        r"^[\W_]+$",
        r"^Microsoft",
        r"^WordDocument$",
        r"^CompObj$",
        r"^SummaryInformation$",
        r"^[A-Za-z0-9+/=]{40,}$",
    ]
    keywords = re.compile(
        r"(assurance|automobile|contrat|garantie|responsabilit|souscription|prime|tarification|chapitre|objectif|résumé|introduction|évaluation|question|véhicule|conducteur|assuré|risque|dommage)",
        re.I,
    )
    for chunk in chunks:
        for raw in re.split(r"[\r\n]+", chunk):
            line = clean_line(raw)
            if len(line) < 3 or len(line) > 500:
                continue
            if any(re.search(pattern, line) for pattern in noise_patterns):
                continue
            if not keywords.search(line) and len(line.split()) < 4:
                continue
            key = line.lower()
            if key in seen:
                continue
            seen.add(key)
            lines.append(line)
    return lines


def make_outline(lines: list[str]) -> str:
    title_patterns = [
        r"^Chapitre\s+\d+",
        r"^\d+\.\s+",
        r"^La\s+",
        r"^Les\s+",
        r"^L[’']",
        r"^Résumé",
        r"^Introduction",
        r"^Objectifs",
        r"^Evaluation|^Évaluation",
    ]
    out = ["# Module III - Assurance Automobile", ""]
    out.append("Extraction passive depuis le fichier DOC fourni.")
    out.append("")
    out.append("## Lignes candidates")
    for line in lines:
        marker = "-"
        if any(re.search(pattern, line, re.I) for pattern in title_patterns):
            marker = "###"
        if marker == "###":
            out.append("")
            out.append(f"### {line}")
        else:
            out.append(f"- {line}")
    out.append("")
    return "\n".join(out)


def main() -> None:
    data = DOC_PATH.read_bytes()
    ascii_chunks = extract_asciiish(data)
    utf16_chunks = extract_utf16le(data)
    chunks = utf16_chunks + ascii_chunks
    lines = meaningful_lines(chunks)
    OUT_RAW.write_text("\n\n--- chunk ---\n\n".join(chunks), encoding="utf-8", errors="ignore")
    OUT_MD.write_text(make_outline(lines), encoding="utf-8")
    print(
        json.dumps(
            {
                "bytes": len(data),
                "ascii_chunks": len(ascii_chunks),
                "utf16_chunks": len(utf16_chunks),
                "candidate_lines": len(lines),
                "raw": str(OUT_RAW.resolve()),
                "outline": str(OUT_MD.resolve()),
                "preview": lines[:30],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
