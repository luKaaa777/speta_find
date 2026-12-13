"""Generate the fake fixture set: 38 notary documents (30 Dutch/English, 8 Romanian),
never real client data.

    python -m tests.fixtures.generate [OUT_DIR]

Writes the files plus manifest.json (expected type and date per file) to
tests/fixtures/docs/ by default. All people, companies and the notary are invented.
The set mixes text PDFs, scanned PDFs (pages rendered to images), DOCX and JPG, spans
2015-2026, and reuses names and addresses on purpose.
"""

from __future__ import annotations

import io
import json
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from app.ingest.convert import find_font

HERE = Path(__file__).parent
DEFAULT_OUT = HERE / "docs"

NOTARY = "mr. Johanna Wilhelmina van Dam"
MONTHS_NL = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
             "september", "oktober", "november", "december"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December"]
_UNITS = ["", "een", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen"]
_TEENS = ["tien", "elf", "twaalf", "dertien", "veertien", "vijftien", "zestien", "zeventien",
          "achttien", "negentien"]
_TENS = ["", "", "twintig", "dertig", "veertig", "vijftig", "zestig", "zeventig", "tachtig", "negentig"]


def nl_number(n: int) -> str:
    if n < 10:
        return _UNITS[n]
    if n < 20:
        return _TEENS[n - 10]
    tens, unit = divmod(n, 10)
    if unit == 0:
        return _TENS[tens]
    joiner = "ën" if _UNITS[unit].endswith("e") else "en"
    return f"{_UNITS[unit]}{joiner}{_TENS[tens]}"


def date_words(d: date) -> str:
    year = "tweeduizend" + (f" {nl_number(d.year - 2000)}" if d.year > 2000 else "")
    return f"{nl_number(d.day)} {MONTHS_NL[d.month - 1]} {year}"


def date_nl(d: date) -> str:
    return f"{d.day} {MONTHS_NL[d.month - 1]} {d.year}"


def date_en(d: date) -> str:
    return f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"


def date_num(d: date) -> str:
    return d.strftime("%d-%m-%Y")


# ---------------------------------------------------------------------------
# Boilerplate

DEED_TAIL = """LASTEN EN BEPERKINGEN
Het verkochte wordt geleverd vrij van hypotheken, beslagen en inschrijvingen daarvan, en vrij
van andere beperkte rechten dan die welke koper uitdrukkelijk heeft aanvaard. Koper aanvaardt
de erfdienstbaarheden en kwalitatieve verplichtingen die blijken uit de openbare registers.

OVERDRACHTSBELASTING
Koper is ter zake van deze verkrijging overdrachtsbelasting verschuldigd, tenzij een
vrijstelling van toepassing is. Partijen verzoeken de notaris de belasting op aangifte te
voldoen.

WOONPLAATSKEUZE
Voor de uitvoering van deze akte kiezen partijen woonplaats ten kantore van de bewaarder van
deze akte.

SLOT AKTE
Waarvan akte, verleden te {city} op de datum in het hoofd van deze akte vermeld. De zakelijke
inhoud van deze akte is aan de comparanten opgegeven en toegelicht. Zij hebben verklaard op
volledige voorlezing van de akte geen prijs te stellen, tijdig voor het verlijden van de akte
van de inhoud kennis te hebben genomen en met de inhoud in te stemmen. Onmiddellijk na
beperkte voorlezing is deze akte door de comparanten en mij, notaris, ondertekend."""

WILL_BODY = """De comparant verklaarde allereerst alle uiterste wilsbeschikkingen die hij of zij voor
het verlijden van deze akte heeft gemaakt te herroepen.

ERFSTELLING
{heirs}

EXECUTELE
Ik benoem tot executeur {executor}. De executeur heeft tot taak de goederen van de
nalatenschap te beheren en de schulden der nalatenschap te voldoen.

Waarvan akte, verleden te {city} op de datum in het hoofd van deze akte vermeld. De comparant
is mij, notaris, bekend. Na zakelijke opgave en toelichting heeft de comparant verklaard van de
inhoud kennis te hebben genomen en op volledige voorlezing geen prijs te stellen."""


def deed_of_sale(d, ref, seller, seller_info, buyer, buyer_info, street, city, kadaster, price, prev):
    return [
        f"AKTE VAN LEVERING\nKenmerk: {ref}\n\n"
        f"Heden, {date_words(d)}, verschenen voor mij, {NOTARY}, notaris te Utrecht:\n\n"
        f"1. {seller}, {seller_info}, hierna te noemen: 'verkoper';\n\n"
        f"2. {buyer}, {buyer_info}, hierna te noemen: 'koper'.\n\n"
        "De comparanten verklaren dat verkoper aan koper heeft verkocht en dat koper van verkoper "
        "heeft gekocht het hierna omschreven registergoed, blijkens een koopovereenkomst die door "
        "partijen is ondertekend. Ter uitvoering daarvan levert verkoper hierbij aan koper, die "
        "aanvaardt, het hierna omschreven registergoed.",
        "OMSCHRIJVING VAN HET VERKOCHTE\n"
        f"Het woonhuis met ondergrond, tuin en verdere aanhorigheden, staande en gelegen te {city} "
        f"aan de {street}, kadastraal bekend gemeente {city}, {kadaster}.\n\n"
        f"VERKRIJGING\nVerkoper heeft het verkochte verkregen {prev}.\n\n"
        f"KOOPPRIJS\nDe koopprijs bedraagt {price} euro, welk bedrag koper heeft voldaan door "
        "storting op de kwaliteitsrekening van de notaris. Verkoper verleent koper kwijting voor de "
        "betaling van de koopprijs.\n\n"
        "FEITELIJKE LEVERING\nHet verkochte wordt heden in eigendom en feitelijk aan koper geleverd, "
        "vrij van huur en gebruik, met de sleutels.",
        DEED_TAIL.format(city="Utrecht"),
    ]


def mortgage(d, ref, borrower, info, street, city, kadaster, amount):
    return [
        f"HYPOTHEEKAKTE\nKenmerk: {ref}\n\n"
        f"Heden, {date_words(d)}, verscheen voor mij, {NOTARY}, notaris te Utrecht:\n\n"
        f"{borrower}, {info}, hierna te noemen: 'hypotheekgever'.\n\n"
        "De comparant verklaarde dat de hypotheekgever met de Hollandse Hypotheekbank N.V., "
        "gevestigd te Amsterdam, hierna te noemen: 'de bank', een overeenkomst van geldlening heeft "
        f"gesloten tot een hoofdsom van {amount} euro, en ter zekerheid daarvan hypotheekrecht "
        "verleent op het hierna omschreven registergoed.",
        "HET ONDERPAND\n"
        f"Het woonhuis staande en gelegen te {city} aan de {street}, kadastraal bekend gemeente "
        f"{city}, {kadaster}.\n\n"
        "HYPOTHEEKRECHT\nTot zekerheid voor de terugbetaling van al hetgeen de bank te vorderen heeft "
        f"of zal hebben, verleent de hypotheekgever aan de bank het recht van hypotheek tot een bedrag "
        f"van {amount} euro, te vermeerderen met renten en kosten, die tezamen worden begroot op "
        "veertig procent van de hoofdsom.\n\n"
        "ALGEMENE VOORWAARDEN\nOp deze hypotheek zijn van toepassing de Algemene Voorwaarden voor "
        "Hypotheken van de bank, waarvan de hypotheekgever een exemplaar heeft ontvangen.\n\n"
        "Waarvan akte, verleden te Utrecht op de datum in het hoofd van deze akte vermeld.",
    ]


def will(d, ref, testator, info, heirs, executor):
    return [
        f"TESTAMENT\nKenmerk: {ref}\n\n"
        f"Heden, {date_words(d)}, verscheen voor mij, {NOTARY}, notaris te Utrecht:\n\n"
        f"{testator}, {info}.\n\n" + WILL_BODY.format(heirs=heirs, executor=executor, city="Utrecht")
    ]


def letter(city, d_text, subject, salutation, body, sender):
    return [f"{city}, {d_text}\n\nBetreft: {subject}\n\n{salutation}\n\n{body}\n\nMet vriendelijke groet,\n\n{sender}\nNotariskantoor Van Dam, Oudegracht 210, Utrecht"]


def letter_en(city, d_text, subject, salutation, body, sender):
    return [f"{city}, {d_text}\n\nRe: {subject}\n\n{salutation}\n\n{body}\n\nKind regards,\n\n{sender}"]


# ---------------------------------------------------------------------------
# The 30 documents

@dataclass
class Fixture:
    filename: str
    fmt: str  # text_pdf | scanned_pdf | docx | jpg
    doc_type: str
    date: date
    pages: list[str]


def fixtures() -> list[Fixture]:
    D = date
    F = Fixture
    k12 = "sectie K, nummer 4417, groot een are vierentwintig centiare"
    return [
        F("01_levering_kerkstraat12_2024.pdf", "text_pdf", "deed_of_sale", D(2024, 3, 18),
          deed_of_sale(D(2024, 3, 18), "2024.0312/JvD", "Pieter Jansen",
                       "geboren te Utrecht op 4 mei 1961, wonende te 3511 AB Utrecht, Kerkstraat 12",
                       "Sanne Visser", "geboren te Zwolle op 14 juli 1988, wonende te Amersfoort",
                       "Kerkstraat 12", "Utrecht", k12, "485.000",
                       "door inschrijving van een afschrift van een akte van levering op 2 juni 2016 verleden "
                       "voor mr. J.W. van Dam, notaris te Utrecht")),
        F("02_scan_levering_kerkstraat_2016.pdf", "scanned_pdf", "deed_of_sale", D(2016, 6, 2),
          deed_of_sale(D(2016, 6, 2), "2016.0544/JvD", "Willem Bos",
                       "geboren te Amersfoort op 12 januari 1955, wonende te Amersfoort",
                       "Pieter Jansen", "geboren te Utrecht op 4 mei 1961, wonende te Utrecht",
                       "Kerkstraat 12", "Utrecht", k12, "312.500",
                       "door inschrijving van een afschrift van een akte van levering in het jaar 1998")),
        F("03_hypotheek_visser_2024.docx", "docx", "mortgage_deed", D(2024, 3, 18),
          mortgage(D(2024, 3, 18), "2024.0313/JvD", "Sanne Visser",
                   "geboren te Zwolle op 14 juli 1988, wonende te Utrecht, Kerkstraat 12",
                   "Kerkstraat 12", "Utrecht", k12, "390.000")),
        F("04_testament_h_de_vries_2015.pdf", "text_pdf", "will", D(2015, 9, 10),
          will(D(2015, 9, 10), "2015.0871/JvD", "de heer Hendrik de Vries",
               "geboren te Gouda op 3 maart 1941, wonende te 3581 CD Utrecht, Lindelaan 3, gehuwd met "
               "mevrouw Margaretha Smit",
               "Ik benoem tot mijn enige erfgenaam mijn echtgenote, Margaretha Smit. Indien zij mij niet "
               "overleeft, benoem ik tot mijn erfgenamen mijn kinderen Johan de Vries en Ellen de Vries, "
               "ieder voor een gelijk deel.", "mijn echtgenote Margaretha Smit")),
        F("05_scan_testament_m_de_vries_2019.pdf", "scanned_pdf", "will", D(2019, 4, 23),
          will(D(2019, 4, 23), "2019.0402/JvD", "mevrouw Margaretha de Vries-Smit",
               "geboren te Delft op 21 augustus 1944, wonende te Utrecht, Lindelaan 3, weduwe van de heer "
               "Hendrik de Vries, die is overleden op 3 oktober 2018",
               "Ik benoem tot mijn erfgenamen mijn kinderen Johan de Vries en Ellen de Vries, ieder voor "
               "de helft. Aan mijn kleindochter Mila de Vries legateer ik mijn sieraden.",
               "mijn zoon Johan de Vries")),
        F("06_brief_nalatenschap_de_vries_2018.docx", "docx", "correspondence", D(2018, 11, 5),
          letter("Utrecht", date_nl(D(2018, 11, 5)), "nalatenschap de heer H. de Vries",
                 "Geachte mevrouw De Vries,",
                 "Allereerst wil ik u namens ons kantoor nogmaals condoleren met het overlijden van uw "
                 "echtgenoot, de heer Hendrik de Vries. Zoals besproken stuur ik u hierbij een overzicht "
                 "van de stappen voor de afwikkeling van de nalatenschap. Op grond van het testament van "
                 "uw echtgenoot bent u enig erfgenaam. Wij vragen een verklaring van erfrecht aan en "
                 "nemen contact op met de bank en de belastingdienst. Wilt u ons de laatste "
                 "bankafschriften en de polis van de uitvaartverzekering toesturen?",
                 NOTARY)),
        F("07_huwelijksvoorwaarden_bakker_mulder_2017.pdf", "text_pdf", "marriage_agreement", D(2017, 5, 12),
          [f"HUWELIJKSE VOORWAARDEN\nKenmerk: 2017.0455/JvD\n\nHeden, {date_words(D(2017, 5, 12))}, "
           f"verschenen voor mij, {NOTARY}, notaris te Utrecht:\n\n1. de heer Thomas Bakker, geboren te "
           "Zeist op 9 september 1986;\n2. mevrouw Lisa Mulder, geboren te Utrecht op 30 november 1987;\n"
           "beiden wonende te 3701 AA Zeist, Dorpsstraat 5.\n\nDe comparanten verklaren dat zij voornemens "
           "zijn met elkaar in het huwelijk te treden en daarvoor de volgende huwelijkse voorwaarden "
           "vast te stellen.\n\nArtikel 1. Uitsluiting van iedere gemeenschap\nTussen de echtgenoten zal "
           "geen enkele gemeenschap van goederen bestaan.\n\nArtikel 2. Kosten der huishouding\nDe kosten "
           "van de gemeenschappelijke huishouding komen ten laste van de echtgenoten naar evenredigheid "
           "van hun inkomens.\n\nArtikel 3. Periodiek verrekenbeding\nDe echtgenoten verrekenen aan het "
           "einde van ieder kalenderjaar het onverteerde deel van hun inkomens."]),
        F("08_volmacht_bakker_2021.jpg", "jpg", "power_of_attorney", D(2021, 2, 8),
          ["VOLMACHT\n\nDe ondergetekende:\nde heer Thomas Bakker, geboren te Zeist op 9 september 1986, "
           "wonende te Zeist, Dorpsstraat 5,\n\nverleent hierbij volmacht aan:\nmevrouw Lisa Mulder, "
           "wonende te Zeist, Dorpsstraat 5,\n\nom namens hem de woning met ondergrond en tuin, staande en "
           "gelegen te 3701 AA Zeist, Dorpsstraat 5, te verkopen en te leveren aan een door de gevolmachtigde "
           "te bepalen koper, voor een door haar te bepalen koopprijs, de koopprijs in ontvangst te nemen en "
           "daarvoor kwijting te verlenen, en voorts alles te doen wat de gevolmachtigde nuttig of nodig "
           "oordeelt.\n\nGetekend te Zeist op 08-02-2021\n\n\nT. Bakker"]),
        F("09_levering_dorpsstraat5_zeist_2021.pdf", "text_pdf", "deed_of_sale", D(2021, 3, 30),
          deed_of_sale(D(2021, 3, 30), "2021.0298/JvD", "Thomas Bakker en Lisa Mulder",
                       "beiden wonende te Zeist, Dorpsstraat 5, de heer Bakker ten deze vertegenwoordigd door "
                       "mevrouw Mulder krachtens een onderhandse volmacht",
                       "Ahmed El Amrani", "geboren te Rotterdam op 2 februari 1990, wonende te Utrecht",
                       "Dorpsstraat 5", "Zeist", "sectie B, nummer 2210", "520.000",
                       "door inschrijving van een afschrift van een akte van levering in het jaar 2014")),
        F("10_oprichting_bos_bouw_bv_2018.pdf", "text_pdf", "articles_of_association", D(2018, 1, 15),
          [f"OPRICHTING BESLOTEN VENNOOTSCHAP\nKenmerk: 2018.0031/JvD\n\nHeden, {date_words(D(2018, 1, 15))}, "
           f"verscheen voor mij, {NOTARY}, notaris te Utrecht:\nde heer Willem Bos, geboren te Amersfoort "
           "op 12 januari 1955, wonende te 3811 BC Amersfoort, Bosweg 7.\n\nDe comparant verklaarde bij "
           "deze akte een besloten vennootschap met beperkte aansprakelijkheid op te richten met de "
           "volgende statuten.",
           "STATUTEN\n\nArtikel 1. Naam en zetel\n1. De vennootschap draagt de naam: Bos Bouw B.V.\n2. Zij "
           "heeft haar zetel te Amersfoort.\n\nArtikel 2. Doel\nDe vennootschap heeft ten doel het "
           "uitoefenen van een aannemings- en bouwbedrijf, het ontwikkelen van onroerende zaken en het "
           "deelnemen in andere ondernemingen.\n\nArtikel 3. Kapitaal en aandelen\nDe aandelen luiden op "
           "naam en hebben een nominale waarde van een euro elk.\n\nArtikel 4. Bestuur\nHet bestuur bestaat "
           "uit een of meer bestuurders. Als eerste bestuurder wordt benoemd de heer Willem Bos."]),
        F("11_statutenwijziging_bos_bouw_2023.docx", "docx", "articles_of_association", D(2023, 7, 4),
          [f"AKTE VAN STATUTENWIJZIGING\nKenmerk: 2023.0611/JvD\n\nHeden, {date_words(D(2023, 7, 4))}, "
           f"verscheen voor mij, {NOTARY}, notaris te Utrecht:\nmevrouw Lotte Bos, geboren te Amersfoort op "
           "6 april 1984, handelend als schriftelijk gevolmachtigde van de algemene vergadering van de "
           "besloten vennootschap Bos Bouw B.V., gevestigd te Amersfoort.\n\nDe comparant verklaarde dat "
           "de algemene vergadering van de vennootschap heeft besloten de statuten gedeeltelijk te "
           "wijzigen. De statuten van de vennootschap zijn laatstelijk vastgesteld bij akte van "
           "oprichting op 15 januari 2018 verleden.\n\nArtikel 2 komt te luiden als volgt:\nDe "
           "vennootschap heeft ten doel het uitoefenen van een bouwbedrijf, renovatie en verduurzaming "
           "van woningen, alsmede het beheren van vastgoed.\n\nArtikel 4 lid 1 komt te luiden: Het "
           "bestuur bestaat uit twee bestuurders: de heer Willem Bos en mevrouw Lotte Bos."]),
        F("12_kopie_paspoort_visser.jpg", "jpg", "id_copy", D(2020, 2, 20),
          ["KONINKRIJK DER NEDERLANDEN - KINGDOM OF THE NETHERLANDS\nPASPOORT / PASSPORT\n\n"
           "Datum van afgifte / Date of issue: 20 FEB 2020\n"
           "Naam / Surname: VISSER\nVoornamen / Given names: SANNE\nNationaliteit / Nationality: Nederlandse\n"
           "Geboortedatum / Date of birth: 14 JUL 1988\nGeboorteplaats / Place of birth: ZWOLLE\n"
           "Geldig tot / Date of expiry: 20 FEB 2030\nDocumentnummer / Document no.: NV4K8R2P1\n\n"
           "Kopie ten behoeve van identificatie, dossier 2024.0312"]),
        F("13_letter_valuation_jansen_2023.pdf", "text_pdf", "correspondence", D(2023, 11, 2),
          letter_en("Utrecht", date_en(D(2023, 11, 2)), "valuation of your property",
                    "Dear Mr Jansen,",
                    "Thank you for your call last week. As requested, we have asked an independent valuer "
                    "to assess the market value of your house at Kerkstraat 12 in Utrecht, in preparation "
                    "for a possible sale next year. The valuer will contact you to schedule a visit. We "
                    "would also like to receive a copy of the energy label and the most recent property "
                    "tax assessment. Once the valuation report is available, we will discuss the next "
                    "steps with you, including the draft purchase agreement.",
                    NOTARY)),
        F("14_scan_hypotheek_jansen_2016.pdf", "scanned_pdf", "mortgage_deed", D(2016, 6, 2),
          mortgage(D(2016, 6, 2), "2016.0545/JvD", "Pieter Jansen",
                   "geboren te Utrecht op 4 mei 1961, wonende te Utrecht", "Kerkstraat 12", "Utrecht",
                   k12, "250.000")),
        F("15_levering_lindelaan8_amersfoort_2019.docx", "docx", "deed_of_sale", D(2019, 8, 15),
          deed_of_sale(D(2019, 8, 15), "2019.0733/JvD", "Kees Meijer",
                       "geboren te Leusden op 17 oktober 1950, wonende te Utrecht",
                       "Anna Jansen", "geboren te Amersfoort op 25 december 1979, wonende te Amersfoort",
                       "Lindelaan 8", "Amersfoort", "sectie F, nummer 918", "365.000",
                       "door inschrijving van een afschrift van een akte van levering in het jaar 1985")),
        F("16_testament_anna_jansen_2022.pdf", "text_pdf", "will", D(2022, 12, 1),
          will(D(2022, 12, 1), "2022.1104/JvD", "mevrouw Anna Jansen",
               "geboren te Amersfoort op 25 december 1979, wonende te 3818 EF Amersfoort, Lindelaan 8, "
               "ongehuwd",
               "Ik benoem tot mijn enige erfgenaam mijn broer Mark Jansen. Aan de Stichting De Linde te "
               "Utrecht legateer ik een bedrag van tienduizend euro, vrij van rechten en kosten.",
               "mijn broer Mark Jansen")),
        F("17_power_of_attorney_meijer_2020.pdf", "text_pdf", "power_of_attorney", D(2020, 10, 19),
          ["POWER OF ATTORNEY\n\nThe undersigned:\nMr Kees Meijer, born in Leusden on 17 October 1950, "
           "residing at Oudegracht 101, Utrecht, the Netherlands,\n\nhereby appoints:\nMr Daan de Boer, "
           "residing in Houten, the Netherlands,\n\nas his attorney-in-fact, to represent him in all "
           "matters relating to the management of his bank accounts and investments, to sign on his "
           "behalf any documents required for that purpose, and to receive and give receipt for any "
           "payments.\n\nThis power of attorney is governed by Dutch law.\n\nSigned in Utrecht on "
           f"{date_en(D(2020, 10, 19))}\n\n\nK. Meijer"]),
        F("18_samenlevingscontract_smit_van_den_berg_2020.pdf", "text_pdf", "other", D(2020, 6, 30),
          [f"SAMENLEVINGSOVEREENKOMST\nKenmerk: 2020.0577/JvD\n\nHeden, {date_words(D(2020, 6, 30))}, "
           f"verschenen voor mij, {NOTARY}, notaris te Utrecht:\n1. de heer Jeroen Smit, geboren te "
           "Nieuwegein op 8 maart 1991;\n2. mevrouw Fatima van den Berg, geboren te Utrecht op 19 mei 1992;\n"
           "beiden wonende te Utrecht.\n\nDe comparanten verklaren dat zij samenwonen en hun "
           "samenleving als volgt wensen te regelen.\n\nArtikel 1. Inboedel\nIeder blijft eigenaar van de "
           "goederen die hij of zij inbrengt. Gezamenlijk aangeschafte goederen zijn van beiden ieder "
           "voor de helft.\n\nArtikel 2. Kosten\nDe kosten van de huishouding worden gedragen naar "
           "evenredigheid van de inkomens.\n\nArtikel 3. Einde\nBij beëindiging van de samenleving wordt "
           "de gemeenschappelijke woning verdeeld volgens de verhouding van ieders inbreng."]),
        F("19_levering_molenweg21_houten_2020.jpg", "jpg", "deed_of_sale", D(2020, 9, 1),
          [f"AKTE VAN LEVERING\nKenmerk: 2020.0790/JvD\n\nHeden, {date_words(D(2020, 9, 1))}, verschenen "
           f"voor mij, {NOTARY}, notaris te Utrecht:\n1. de heer Gerrit de Boer, wonende te Houten, "
           "hierna te noemen: 'verkoper';\n2. de heer Jeroen Smit en mevrouw Fatima van den Berg, "
           "wonende te Utrecht, hierna te noemen: 'koper'.\n\nVerkoper levert hierbij aan koper, die ieder "
           "voor de onverdeelde helft aanvaarden: het woonhuis met tuin, staande en gelegen te 3991 GH "
           "Houten, Molenweg 21, kadastraal bekend gemeente Houten, sectie C, nummer 1530.\n\nDe koopprijs "
           "bedraagt vierhonderdtienduizend euro (410.000 euro) en is voldaan op de kwaliteitsrekening "
           "van de notaris.\n\nWaarvan akte, verleden te Utrecht op de datum in het hoofd vermeld."]),
        F("20_hypotheek_smit_van_den_berg_2020.pdf", "text_pdf", "mortgage_deed", D(2020, 9, 1),
          mortgage(D(2020, 9, 1), "2020.0791/JvD", "Jeroen Smit en Fatima van den Berg",
                   "beiden wonende te Houten, Molenweg 21", "Molenweg 21", "Houten",
                   "sectie C, nummer 1530", "370.000")),
        F("21_huwelijksvoorwaarden_el_amrani_bakker_2022.docx", "docx", "marriage_agreement", D(2022, 4, 9),
          [f"HUWELIJKSE VOORWAARDEN\nKenmerk: 2022.0350/JvD\n\nHeden, {date_words(D(2022, 4, 9))}, "
           f"verschenen voor mij, {NOTARY}, notaris te Utrecht:\n1. de heer Ahmed El Amrani, geboren te "
           "Rotterdam op 2 februari 1990;\n2. mevrouw Noor Bakker, geboren te Zeist op 15 juni 1991;\n"
           "beiden wonende te 3701 AA Zeist, Dorpsstraat 5.\n\nDe comparanten, die voornemens zijn met "
           "elkaar in het huwelijk te treden, verklaren de volgende huwelijkse voorwaarden vast te "
           "stellen.\n\nArtikel 1. Beperkte gemeenschap\nTussen de echtgenoten bestaat een beperkte "
           "gemeenschap van goederen, waarbuiten blijven alle goederen die voor het huwelijk aan een "
           "der echtgenoten toebehoorden, waaronder de woning Dorpsstraat 5 te Zeist.\n\nArtikel 2. "
           "Onderneming\nDe onderneming van de heer El Amrani valt buiten iedere gemeenschap."]),
        F("22_brief_overdracht_dorpsstraat5_2021.pdf", "text_pdf", "correspondence", D(2021, 4, 12),
          letter("Utrecht", date_nl(D(2021, 4, 12)), "eigendomsoverdracht Dorpsstraat 5 te Zeist",
                 "Geachte heer El Amrani,",
                 "Hierbij bevestig ik dat de akte van levering van de woning Dorpsstraat 5 te Zeist op 30 "
                 "maart 2021 is ingeschreven in de openbare registers van het Kadaster. U bent daarmee "
                 "eigenaar geworden van de woning. Bijgaand ontvangt u een afschrift van de akte en de "
                 "eindafrekening. Het saldo op de kwaliteitsrekening is aan de verkopers, de heer Bakker "
                 "en mevrouw Mulder, uitbetaald.",
                 NOTARY)),
        F("23_scan_testament_meijer_2016.pdf", "scanned_pdf", "will", D(2016, 2, 29),
          will(D(2016, 2, 29), "2016.0177/JvD", "de heer Kees Meijer",
               "geboren te Leusden op 17 oktober 1950, wonende te Utrecht, Oudegracht 101, weduwnaar",
               "Ik benoem tot mijn erfgenamen de Stichting De Linde te Utrecht voor een vierde deel en mijn "
               "neef Daan de Boer voor drie vierde deel.", "mijn neef Daan de Boer")),
        F("24_oprichting_stichting_de_linde_2015.pdf", "text_pdf", "articles_of_association", D(2015, 11, 23),
          [f"OPRICHTING STICHTING\nKenmerk: 2015.1010/JvD\n\nHeden, {date_words(D(2015, 11, 23))}, "
           f"verschenen voor mij, {NOTARY}, notaris te Utrecht:\n1. mevrouw Ellen de Vries, wonende te "
           "Utrecht;\n2. de heer Mark Jansen, wonende te Amersfoort.\n\nDe comparanten verklaren bij deze "
           "akte een stichting op te richten en daarvoor de volgende statuten vast te stellen.\n\n"
           "Artikel 1. Naam en zetel\nDe stichting draagt de naam: Stichting De Linde. Zij heeft haar zetel "
           "te Utrecht.\n\nArtikel 2. Doel\nDe stichting heeft ten doel het ondersteunen van ouderen in de "
           "wijk Oost te Utrecht, onder meer door het organiseren van bezoek en vervoer.\n\nArtikel 3. "
           "Bestuur\nHet bestuur bestaat uit ten minste drie personen."]),
        F("25_levenstestament_m_de_vries_2025.pdf", "text_pdf", "power_of_attorney", D(2025, 1, 14),
          [f"LEVENSTESTAMENT (VOLMACHT)\nKenmerk: 2025.0021/JvD\n\nHeden, {date_words(D(2025, 1, 14))}, "
           f"verscheen voor mij, {NOTARY}, notaris te Utrecht:\nmevrouw Margaretha de Vries-Smit, geboren "
           "te Delft op 21 augustus 1944, wonende te Utrecht, Lindelaan 3, weduwe.\n\nDe comparante "
           "verklaarde voor het geval zij niet langer zelf haar belangen kan behartigen, algemene "
           "volmacht te verlenen aan haar zoon, de heer Johan de Vries, wonende te Bunnik, en bij diens "
           "ontstentenis aan haar dochter, mevrouw Ellen de Vries.\n\nDe gevolmachtigde is bevoegd tot "
           "het beheren van haar vermogen, het verkopen van haar woning Lindelaan 3 te Utrecht indien "
           "opname in een zorginstelling dat nodig maakt, en het nemen van medische beslissingen in "
           "overleg met de behandelend arts."]),
        F("26_levering_molenweg21_houten_2015.docx", "docx", "deed_of_sale", D(2015, 3, 12),
          deed_of_sale(D(2015, 3, 12), "2015.0220/JvD", "Willem Bos",
                       "geboren te Amersfoort op 12 januari 1955, wonende te Amersfoort",
                       "Gerrit de Boer", "wonende te Houten",
                       "Molenweg 21", "Houten", "sectie C, nummer 1530", "289.000",
                       "door inschrijving van een afschrift van een akte van levering in het jaar 2001")),
        F("27_letter_bank_visser_mortgage_2026.pdf", "text_pdf", "correspondence", D(2026, 1, 20),
          letter_en("Amsterdam", date_en(D(2026, 1, 20)), "interest rate review, loan 7781-2290",
                    "Dear Ms Visser,",
                    "The fixed interest period of the mortgage loan on your home at Kerkstraat 12 in "
                    "Utrecht ends on 1 April 2026. We invite you to choose a new fixed interest period. "
                    "A copy of this letter has been sent to your notary for the file. If we do not "
                    "receive your choice before 1 March, the loan will continue at the variable rate.",
                    "Hollandse Hypotheekbank N.V., Customer Service")),
        F("28_levering_appartement_oudegracht_2026.pdf", "text_pdf", "deed_of_sale", D(2026, 10, 5),
          deed_of_sale(D(2026, 10, 5), "2026.0915/JvD", "Kees Meijer",
                       "geboren te Leusden op 17 oktober 1950, wonende te Utrecht, Oudegracht 101",
                       "Lotte Bos", "geboren te Amersfoort op 6 april 1984, wonende te Amersfoort",
                       "Oudegracht 101 (appartementsrecht, tweede verdieping)", "Utrecht",
                       "sectie A, nummer 3301 A 4", "435.000",
                       "door inschrijving van een afschrift van een akte van levering in het jaar 1992")),
        F("29_kopie_id_meijer_2025.jpg", "jpg", "id_copy", D(2025, 5, 30),
          ["KONINKRIJK DER NEDERLANDEN\nIDENTITEITSKAART / IDENTITY CARD\n\n"
           "Datum van afgifte / Date of issue: 30 MEI 2025\n"
           "Naam / Surname: MEIJER\nVoornamen / Given names: KEES\nGeboortedatum / Date of birth: 17 OKT 1950\n"
           "Geboorteplaats / Place of birth: LEUSDEN\nGeldig tot / Date of expiry: 30 MEI 2035\n\n"
           "Kopie ten behoeve van identificatie, dossier 2026.0915"]),
        F("30_scan_verdeling_nalatenschap_de_vries_2020.pdf", "scanned_pdf", "other", D(2020, 2, 14),
          [f"AKTE VAN VERDELING\nKenmerk: 2020.0133/JvD\n\nHeden, {date_words(D(2020, 2, 14))}, "
           f"verschenen voor mij, {NOTARY}, notaris te Utrecht:\n1. mevrouw Margaretha de Vries-Smit, "
           "wonende te Utrecht, Lindelaan 3;\n2. de heer Johan de Vries, wonende te Bunnik;\n3. mevrouw "
           "Ellen de Vries, wonende te Utrecht.\n\nDe comparanten verklaren dat op 3 oktober 2018 is "
           "overleden de heer Hendrik de Vries, en dat zij zijn erfgenamen zijn. Zij gaan over tot "
           "verdeling van de nalatenschap.\n\nToedeling\nAan mevrouw Margaretha de Vries-Smit wordt "
           "toegedeeld: de woning Lindelaan 3 te Utrecht met inboedel. Aan de heer Johan de Vries en "
           "mevrouw Ellen de Vries wordt ieder toegedeeld de helft van het banksaldo en de effecten.\n\n"
           "Kwijting\nPartijen verlenen elkaar over en weer kwijting en verklaren de nalatenschap "
           "hiermee volledig te hebben verdeeld."]),
    ]


# ---------------------------------------------------------------------------
# Romanian documents (31-38)

NOTAR_RO = "notar public Adriana-Maria Stoica"
MONTHS_RO = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august",
             "septembrie", "octombrie", "noiembrie", "decembrie"]


def date_ro(d: date) -> str:
    return f"{d.day} {MONTHS_RO[d.month - 1]} {d.year}"


def incheiere(d: date, nr: int, act: str, parties: str) -> str:
    """The notarial closing that states the deed's own date (last page)."""
    return (
        f"ROMÂNIA\nUNIUNEA NAȚIONALĂ A NOTARILOR PUBLICI\nBirou Individual Notarial Adriana-Maria Stoica\n"
        f"Cluj-Napoca, str. Memorandumului nr. 10\n\nÎNCHEIERE DE AUTENTIFICARE NR. {nr}\n"
        f"Anul {d.year}, luna {MONTHS_RO[d.month - 1]}, ziua {d.day}\n\n"
        f"În fața mea, {NOTAR_RO}, s-au prezentat: {parties}, care, după citirea actului, au "
        f"consimțit la autentificarea prezentului înscris ({act}) și au semnat toate exemplarele.\n"
        f"În temeiul art. 12 lit. b) din Legea nr. 36/1995 a notarilor publici și a activității "
        f"notariale, republicată, cu modificările ulterioare,\nSE DECLARĂ AUTENTIC PREZENTUL ÎNSCRIS.\n"
        f"S-a încasat onorariul de ... lei cu bon fiscal nr. {nr + 3000}.\n\nNOTAR PUBLIC,\nL.S."
    )


def fixtures_ro() -> list[Fixture]:
    D = date
    F = Fixture
    popescu = ("POPESCU ION, cetățean român, născut la data de 03.04.1958 în municipiul Cluj-Napoca, "
               "domiciliat în Cluj-Napoca, str. Lalelelor nr. 5, ap. 12, identificat cu C.I. seria KX "
               "nr. 482915, eliberată de SPCLEP Cluj-Napoca la data de 11.02.2015, CNP 1580403120018")
    ionescu = ("IONESCU MARIA, cetățean român, născută la data de 21.09.1985 în municipiul Turda, "
               "domiciliată în Turda, str. Republicii nr. 44, identificată cu C.I. seria TC nr. 117302, "
               "eliberată de SPCLEP Turda la data de 30.06.2019, CNP 2850921125789")
    return [
        F("31_contract_vanzare_apartament_popescu_2024.pdf", "text_pdf", "deed_of_sale", D(2024, 3, 18), [
            "CONTRACT DE VÂNZARE-CUMPĂRARE\n\nSubsemnații:\n1. " + popescu + ", în calitate de "
            "VÂNZĂTOR, și\n2. " + ionescu + ", în calitate de CUMPĂRĂTOARE,\nam convenit încheierea "
            "prezentului contract, în următoarele condiții:\n\nArt. 1. Obiectul contractului\n"
            "Subsemnatul POPESCU ION vând, iar subsemnata IONESCU MARIA cumpăr, dreptul de proprietate "
            "asupra apartamentului nr. 12, situat în Cluj-Napoca, str. Lalelelor nr. 5, et. 3, jud. Cluj, "
            "compus din 2 camere și dependințe, cu suprafața utilă de 54,20 mp, înscris în cartea "
            "funciară nr. 301455-C1-U12 a localității Cluj-Napoca, cu nr. cadastral 301455-C1-U12.",
            "Art. 2. Proveniența\nVânzătorul a dobândit imobilul prin contractul de vânzare-cumpărare "
            "autentificat sub nr. 2214 din 12.03.2010 de notar public Ioan Rusu.\n\nArt. 3. Prețul\n"
            "Prețul vânzării este de 92.000 euro, achitat integral astăzi, data autentificării, prin "
            "transfer bancar, vânzătorul declarând că l-a primit.\n\nArt. 4. Predarea\nPredarea "
            "imobilului se face la data autentificării. Cumpărătoarea suportă impozitul pe clădiri de la "
            "data dobândirii.\n\nArt. 5. Garanții\nVânzătorul garantează pe cumpărătoare contra "
            "evicțiunii și a viciilor ascunse, declarând că imobilul nu este grevat de sarcini.",
            incheiere(D(2024, 3, 18), 845, "contract de vânzare-cumpărare", "POPESCU ION și IONESCU MARIA"),
        ]),
        F("32_scan_contract_ipoteca_ionescu_2024.pdf", "scanned_pdf", "mortgage_deed", D(2024, 3, 19), [
            "CONTRACT DE IPOTECĂ IMOBILIARĂ\nnr. 846 din 19.03.2024\n\nÎntre:\nCREDIT ARDEAL BANK "
            "S.A. (bancă inventată), cu sediul în Cluj-Napoca, str. Horea nr. 101, în calitate de CREDITOR "
            "IPOTECAR, și\n" + ionescu + ", în calitate de DEBITOR IPOTECAR,\n\nArt. 1. Pentru "
            "garantarea creditului ipotecar în valoare de 70.000 euro acordat prin contractul de credit "
            "nr. 2024/CJ/5521, debitoarea constituie în favoarea băncii ipotecă de rangul I asupra "
            "apartamentului nr. 12 din Cluj-Napoca, str. Lalelelor nr. 5, înscris în cartea funciară nr. "
            "301455-C1-U12.\nArt. 2. Se instituie interdicție de înstrăinare, grevare, închiriere, "
            "dezmembrare, alipire, construire, demolare și restructurare a imobilului.\n\n"
            "Încheiat astăzi, 19.03.2024, în Cluj-Napoca, în 4 exemplare.",
        ]),
        F("33_testament_gheorghe_popa_2019.docx", "docx", "will", D(2019, 11, 7), [
            "TESTAMENT\n\nSubsemnatul POPA GHEORGHE, născut la data de 15.01.1941 în comuna Florești, "
            "jud. Cluj, domiciliat în Florești, str. Avram Iancu nr. 7, identificat cu C.I. seria CJ nr. "
            "203344, eliberată de SPCLEP Florești la data de 02.05.2012, fiind sănătos la minte, fără "
            "nicio constrângere, dispun pentru momentul încetării mele din viață următoarele:\n\n"
            "Revoc orice testament anterior.\nLas întreaga mea avere, mobilă și imobilă, soției mele, "
            "POPA ELENA, iar în cazul în care aceasta nu mai este în viață, celor doi copii ai mei, "
            "POPA MIHAI și POPA ANDREEA, în cote egale.\nCasa de locuit din Florești, str. Avram Iancu "
            "nr. 7, înscrisă în CF nr. 55120 Florești, o las soției mele.\n\nÎntocmit și semnat astăzi, "
            f"{date_ro(D(2019, 11, 7))}, în Cluj-Napoca, în fața {NOTAR_RO}.\n\nTESTATOR,\nPOPA GHEORGHE",
        ]),
        F("34_certificat_mostenitor_popa_2023.pdf", "text_pdf", "inheritance_certificate", D(2023, 2, 14), [
            "CERTIFICAT DE MOȘTENITOR NR. 12\nDosar succesoral nr. 31/2022\n\n"
            f"Noi, {NOTAR_RO}, având în vedere cererea înregistrată sub nr. 31/2022, privind succesiunea "
            "defunctului POPA GHEORGHE, decedat la data de 28.10.2022, cu ultimul domiciliu în Florești, "
            "str. Avram Iancu nr. 7, jud. Cluj, în baza dezbaterilor succesorale,\nCONSTATĂM:\n"
            "Masa succesorală se compune din: casa de locuit și terenul aferent de 600 mp din Florești, "
            "str. Avram Iancu nr. 7, înscrise în CF nr. 55120 Florești.\nDefunctul a lăsat testamentul "
            "autentificat sub nr. 1980 din 07.11.2019.\nCalitatea de moștenitor o are: POPA ELENA, soție "
            "supraviețuitoare, legatară universală, cu cota de 1/1.\n\nEliberat astăzi, "
            f"{date_ro(D(2023, 2, 14))}, în Cluj-Napoca.",
        ]),
        F("35_procura_elena_popa_2023.jpg", "jpg", "power_of_attorney", D(2023, 1, 10), [
            "PROCURĂ SPECIALĂ\n\nSubsemnata POPA ELENA, născută la data de 09.08.1946 în Gherla, "
            "domiciliată în Florești, str. Avram Iancu nr. 7, jud. Cluj, identificată cu C.I. seria CJ nr. "
            "203345, împuternicesc prin prezenta pe fiul meu, POPA MIHAI, domiciliat în Cluj-Napoca, "
            "să mă reprezinte la dezbaterea succesiunii defunctului meu soț, POPA GHEORGHE, să accepte "
            "moștenirea în numele meu, să semneze certificatul de moștenitor și orice alte acte necesare, "
            "precum și să mă reprezinte la Oficiul de Cadastru și Publicitate Imobiliară Cluj.\n\n"
            "Data: 10.01.2023\n\nMANDANT,\nPOPA ELENA",
        ]),
        F("36_contract_donatie_teren_floresti_2021.pdf", "text_pdf", "donation_contract", D(2021, 8, 25), [
            "CONTRACT DE DONAȚIE\n\nSubsemnații POPA GHEORGHE și POPA ELENA, domiciliați în Florești, "
            "str. Avram Iancu nr. 7, jud. Cluj, în calitate de DONATORI, donăm fiicei noastre, "
            "POPA ANDREEA, născută la data de 12.12.1979, domiciliată în Florești, în calitate de "
            "DONATARĂ, care acceptă, terenul extravilan în suprafață de 2.500 mp situat în comuna "
            "Florești, tarla 14, parcela 233, înscris în CF nr. 57842 Florești, nr. cadastral 57842.\n"
            "Donația se face fără sarcini. Valoarea terenului este de 40.000 lei.\nDonatarii declară "
            "că au luat la cunoștință situația juridică a terenului.",
            incheiere(D(2021, 8, 25), 1312, "contract de donație", "POPA GHEORGHE, POPA ELENA și POPA ANDREEA"),
        ]),
        F("37_act_constitutiv_agro_verde_srl_2018.docx", "docx", "articles_of_association", D(2018, 5, 3), [
            "ACT CONSTITUTIV\nal societății AGRO VERDE S.R.L.\n\nCap. I. Asociații\n1. MUNTEANU "
            "ANDREI, născut la data de 30.03.1984 în Bistrița, domiciliat în Cluj-Napoca, str. Fabricii "
            "nr. 18;\n2. DUMITRESCU IOANA, născută la data de 17.07.1987 în Dej, domiciliată în "
            "Cluj-Napoca, str. Fabricii nr. 18.\n\nCap. II. Denumirea, forma juridică, sediul\n"
            "Societatea se numește AGRO VERDE S.R.L., are formă juridică de societate cu răspundere "
            "limitată și sediul în Cluj-Napoca, str. Fabricii nr. 18, jud. Cluj.\nCap. III. Obiectul "
            "de activitate: cod CAEN 0111 - Cultivarea cerealelor.\nCap. IV. Capitalul social: 1.000 lei, "
            "100 părți sociale a câte 10 lei, câte 50 pentru fiecare asociat.\nCap. V. Administrarea: "
            "administrator MUNTEANU ANDREI, pe durată nelimitată.\n\nÎncheiat astăzi, "
            f"{date_ro(D(2018, 5, 3))}, în 3 exemplare originale.",
        ]),
        F("38_scan_conventie_matrimoniala_munteanu_2022.pdf", "scanned_pdf", "marriage_agreement", D(2022, 9, 17), [
            "CONVENȚIE MATRIMONIALĂ\n\nSubsemnații:\nMUNTEANU ANDREI, născut la data de 30.03.1984 în "
            "Bistrița, și DUMITRESCU IOANA, născută la data de 17.07.1987 în Dej, ambii domiciliați în "
            "Cluj-Napoca, str. Fabricii nr. 18, viitori soți, încheiem prezenta convenție matrimonială "
            "și alegem ca regim matrimonial SEPARAȚIA DE BUNURI, prevăzut de art. 360-365 Cod civil.\n"
            "Fiecare dintre soți este proprietar exclusiv al bunurilor dobândite înainte de căsătorie "
            "și al celor dobândite în nume propriu în timpul căsătoriei.\nInventarul bunurilor proprii "
            "este anexat prezentei convenții.",
            incheiere(D(2022, 9, 17), 1777, "convenție matrimonială", "MUNTEANU ANDREI și DUMITRESCU IOANA"),
        ]),
    ]


# ---------------------------------------------------------------------------
# Writers

A4 = (595.28, 841.89)  # points
MARGIN = 60


def _font(text: str) -> str:
    """Helvetica covers Western European text; ă, ș, ț need a real font file."""
    if all(ord(c) < 256 for c in text):
        return "Helvetica"
    path = find_font()
    if path is None:
        raise SystemExit("No font with Romanian letters found; install fonts-dejavu or fonts-liberation.")
    if "Unicode" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("Unicode", path))
    return "Unicode"


def _wrap(text: str, font: str, size: float) -> list[str]:
    width = A4[0] - 2 * MARGIN
    lines: list[str] = []
    for para in text.split("\n"):
        lines.extend(simpleSplit(para, font, size, width) or [""])
    return lines


def _text_page(pdf: canvas.Canvas, text: str) -> None:
    """One page of text; the font shrinks until everything fits on the page."""
    font = _font(text)
    size = 10.5
    while True:
        leading = size * 1.25
        lines = _wrap(text, font, size)
        if len(lines) * leading <= A4[1] - 2 * MARGIN or size <= 6:
            break
        size -= 0.5
    y = A4[1] - MARGIN - size
    pdf.setFont(font, size)
    for line in lines:
        pdf.drawString(MARGIN, y, line)
        y -= leading
    pdf.showPage()


def _pdf_bytes(pages: list[str]) -> bytes:
    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4, invariant=1)  # invariant: same bytes on every run
    for text in pages:
        _text_page(pdf, text)
    pdf.save()
    return buf.getvalue()


def text_pdf(pages: list[str], out: Path) -> None:
    out.write_bytes(_pdf_bytes(pages))


def _render_pages(pages: list[str], dpi: int = 200) -> list[Image.Image]:
    doc = pdfium.PdfDocument(_pdf_bytes(pages))
    try:
        return [page.render(scale=dpi / 72, grayscale=True).to_pil().convert("L") for page in doc]
    finally:
        doc.close()


def scanned_pdf(pages: list[str], out: Path) -> None:
    """Pages rendered to images: no text layer at all, like a real scan."""
    images = _render_pages(pages)
    images[0].save(out, format="PDF", save_all=True, append_images=images[1:], resolution=200.0, quality=70)


def jpg(pages: list[str], out: Path) -> None:
    img = _render_pages(pages[:1])[0].convert("RGB")
    img.save(out, format="JPEG", quality=88, dpi=(200, 200))


def docx_file(pages: list[str], out: Path) -> None:
    import docx

    document = docx.Document()
    for i, text in enumerate(pages):
        if i:
            document.add_page_break()
        for para in text.split("\n"):
            document.add_paragraph(para)
    # Fixed metadata so the generated file (and its hash) is the same on every run.
    document.core_properties.author = "Fixture generator"
    document.core_properties.created = document.core_properties.modified = datetime(2026, 1, 1)
    document.save(out)


WRITERS = {"text_pdf": text_pdf, "scanned_pdf": scanned_pdf, "jpg": jpg, "docx": docx_file}


def generate(out_dir: Path = DEFAULT_OUT) -> list[Fixture]:
    out_dir.mkdir(parents=True, exist_ok=True)
    items = fixtures() + fixtures_ro()
    for fx in items:
        WRITERS[fx.fmt](fx.pages, out_dir / fx.filename)
    manifest = {
        fx.filename: {"format": fx.fmt, "doc_type": fx.doc_type, "document_date": fx.date.isoformat()}
        for fx in items
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return items


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    generated = generate(target)
    print(f"Wrote {len(generated)} fixture documents to {target}")
