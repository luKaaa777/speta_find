"""Step 1: turn the user's sentence into search parameters."""

from __future__ import annotations

import logging
import re
from dataclasses import asdict, dataclass, field
from datetime import date

from ..config import get_settings
from ..ingest.metadata import valid_date
from ..llm import LLM, LLMError, get_llm

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """You turn a search request typed by a notary into search parameters for an archive
of "spețe": notarial case studies, each describing a legal situation or question and its
solution (successions, sales, donations, mortgages, family law, powers of attorney,
companies, land registry, taxes, notarial procedure, ...). A file may hold one speță or a
whole collection of them. The archive is mostly in Romanian, some English. The request
usually describes a legal situation or question; it may be in Romanian or English.
Today is {today}.

Fields:
- rewritten_query: the request rewritten as one clear sentence describing the legal
  situation or question the notary needs a solution for. Keep every legal term, name,
  place and date from the request.
- keywords: distinctive legal terms likely to appear literally in a speță on this topic, in
  Romanian (with and without the article, e.g. for an inheritance with a minor heir:
  "succesiune", "moștenitor minor", "acceptarea moștenirii", "autoritatea tutelară",
  "curator"), plus English equivalents. No names or addresses here, no filler words.
- names: names of people or companies in the request, without titles such as domnul,
  doamna, dl., dna., mr, mrs, notar (keep every part of the name: "Ion Popescu",
  "Maria Ionescu-Pop", "de Vries").
- addresses: street addresses or place names in the request, as written.
- doc_types: always an empty list (the archive does not sort spețe by type).
- date_from, date_to: only when the request states a time period for the document
  (e.g. "from 2019", "before 2020", "last year"), as YYYY-MM-DD. Otherwise "".
  A period relative to an event whose date is unknown (e.g. "after her husband died")
  is not a time period."""


def schema(doc_types: list[str]) -> dict:
    str_list = {"type": "array", "items": {"type": "string"}}
    return {
        "type": "object",
        "properties": {
            "rewritten_query": {"type": "string"},
            "keywords": str_list,
            "names": str_list,
            "addresses": str_list,
            "doc_types": {"type": "array", "items": {"type": "string", "enum": doc_types}},
            "date_from": {"type": "string"},
            "date_to": {"type": "string"},
        },
        "required": ["rewritten_query", "keywords", "names", "addresses", "doc_types", "date_from", "date_to"],
        "additionalProperties": False,
    }


@dataclass
class ParsedQuery:
    rewritten_query: str
    keywords: list[str] = field(default_factory=list)
    names: list[str] = field(default_factory=list)
    addresses: list[str] = field(default_factory=list)
    doc_types: list[str] = field(default_factory=list)
    date_from: str | None = None
    date_to: str | None = None
    llm_ok: bool = True

    def to_dict(self) -> dict:
        return asdict(self)


STOPWORDS = set(
    """
    a an and are as at be by for from has have i in is it of on or that the this to was were
    which who with me my find show get look looking need want please document documents file
    files all any some de het een en van in op te dat die voor met is zijn was aan als bij
    of om ook naar door over uit tot er nog maar dan wat wie waar mijn ik zoek zoeken vind
    graag alle document documenten bestand mevrouw meneer heer mevr dhr mr mrs ms
    și si sau în in la pe cu de din pentru că ca care ce un o unei unui al ale lui cel cea
    este sunt era fost am are au mai doar tot toate toți toti vreau caut găsește gaseste
    arată arata găsesc gasesc îmi imi mie meu mea documentul documentele actul actele fișier
    fisier domnul doamna dl dna d-na d-l dlui dnei
    """.split()
)


def _strings(value, limit: int = 20) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value:
        if isinstance(item, str):
            s = " ".join(item.split())[:120]
            if s and s.lower() not in (o.lower() for o in out):
                out.append(s)
    return out[:limit]


def fallback_parse(query: str) -> ParsedQuery:
    words = [w for w in re.findall(r"\w+", query.lower()) if w not in STOPWORDS and len(w) > 1]
    return ParsedQuery(rewritten_query=query, keywords=list(dict.fromkeys(words)), llm_ok=False)


def parse_query(query: str, llm: LLM | None = None) -> ParsedQuery:
    settings = get_settings()
    system = SYSTEM_PROMPT.format(today=date.today().isoformat(), doc_types=", ".join(settings.doc_types))
    try:
        raw = (llm or get_llm()).complete_json(system, f"<request>\n{query}\n</request>", schema(settings.doc_types))
    except LLMError as exc:
        log.warning("Query parsing failed, using raw keywords: %s", exc)
        return fallback_parse(query)
    rewritten = raw.get("rewritten_query")
    parsed = ParsedQuery(
        rewritten_query=rewritten.strip() if isinstance(rewritten, str) and rewritten.strip() else query,
        keywords=_strings(raw.get("keywords")),
        names=_strings(raw.get("names")),
        addresses=_strings(raw.get("addresses")),
        # Spețe are not categorised by type, so a type must never filter them out.
        doc_types=[],
        date_from=valid_date(raw.get("date_from"), today=date(9999, 12, 31)),
        date_to=valid_date(raw.get("date_to"), today=date(9999, 12, 31)),
    )
    if not (parsed.keywords or parsed.names or parsed.addresses):
        parsed.keywords = fallback_parse(query).keywords
    return parsed
