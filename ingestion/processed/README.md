# Processed legal texts

This folder holds the output of LegalEase's ingestion step. Ingestion turns the official PDFs in `data/` into structured data that the app can search, cite and check. So far it covers the **Constitution of India**, the three new criminal laws (the **Bharatiya Nyaya Sanhita (BNS)**, the **Bharatiya Nagarik Suraksha Sanhita (BNSS)** and the **Bharatiya Sakshya Adhiniyam (BSA)**) and the **Legal Services Authorities Act, 1987** (who gets free legal aid, s. 12).

```text
processed/constitution/
  pdf32-283/   the full run: the Preamble and every Part (PDF pages 32–283)
  pdf32-41/    a 10-page sample used to review the format
processed/bns/
  pdf16-112/   the whole BNS, from its title to s. 358 (India Code edition as on 6 October 2025)
processed/bnss/
  pdf18-175/   the whole BNSS, from its title to s. 531, stopping at the First Schedule (same edition date)
processed/bsa/
  pdf10-52/    the whole BSA, from its title to s. 170, stopping at its Schedule (same edition date)
processed/lsa/
  pdf3-19/     the whole Legal Services Authorities Act, 1987 (India Code upload of 13 November 2019)
```

Each folder is named after the PDF page range it covers. To regenerate, use `uv run python -m ingest.constitution` (add `--pages 32-41` for the sample) or `uv run python -m ingest.acts BNS` (or `BNSS`, `BSA`, `LSA`).

If you're new, read the two sections below first. Then open a run's `review.md`, which lays out the whole text in readable form.

---

## Legal terms you'll meet here

You don't need a law background to work on LegalEase, but these words appear throughout the data.

| Term | Meaning | Example |
| --- | --- | --- |
| **Article** | The numbered basic unit of the Constitution. | Art. 21: right to life and personal liberty |
| **Section** | The numbered basic unit of an Act such as the BNS. Cited as "BNS 189". | BNS 189: unlawful assembly |
| **Part** / **Chapter** | A group of articles or sections on one subject. A Chapter is a subdivision of a Part, where there are Parts (the Constitution, the BSA). | Part III: Fundamental Rights; BNS Chapter XI: offences against public tranquillity; BSA Part III: On Proof |
| **Clause, sub-clause, item** | In the Constitution, the numbered pieces inside an article: `(1)`, then `(a)`, then `(i)`. | Art. 19(1)(a): freedom of speech |
| **Sub-section, clause, sub-clause, item** | In an Act, the levels inside a section: `(1)`, then `(a)`, then `(i)`. A sub-clause can open a fourth level, `(a)` again, of items. In a definitions section the numbered items are clauses. | BNS 189(1)(a); BNS 2(8) defines "document"; BNSS 35(1)(b)(ii)(a), one of the reasons that can justify an arrest without warrant |
| **Proviso** | A sentence starting "Provided that…" that adds a condition or exception. | The proviso to Art. 3 |
| **Explanation** | A note inside the text that fixes what a word means. | Art. 3, Explanation I: "State" includes a Union territory |
| **Exception** | A case the offence does not cover, printed "Exception 1.—". | BNS 101, Exception 1: grave and sudden provocation |
| **Illustration** | A worked example printed under a provision, to show how it applies. It helps interpretation but is not itself the rule. | BNS 30, Illustrations (1)–(4) |
| **Long title / enacting formula** | The sentence that says what an Act is for ("An Act to …"), and the words by which Parliament enacts it ("BE it enacted …"). | The BNS long title |
| **Schedule** | Lists, tables and forms at the end of the Constitution or an Act, outside its articles or sections. | The Seventh Schedule's lists of subjects; the BNSS First Schedule, which says whether each offence is cognizable and bailable |
| **Compounding** | Settling a case: the person harmed agrees to drop the charge, which then has the effect of an acquittal. Only offences listed in BNSS s. 359 can be compounded. | Theft (BNS 303(2)) can be compounded by the owner of the stolen property |
| **Amendment** | A change made by a *Constitution (Nth Amendment) Act*. The PDF records each one in a footnote. | Art. 21A was inserted by the 86th Amendment |
| **Inserted / substituted / omitted** | Text added, text replaced, or text removed by an amendment. | Art. 31 was omitted by the 44th Amendment |
| **w.e.f.** | "With effect from": the date a change took legal effect. **w.r.e.f.** means with retrospective effect. | "w.e.f. 1-4-2010" |
| **Not yet notified** | Parliament passed the change, but the government has not yet issued the notice that brings it into force. The **old** text still applies. | The 44th Amendment's change to Art. 22(4) |
| **Struck down / void** | The Supreme Court held a provision unconstitutional. It is still printed, but it has no legal effect. | Art. 371D(5) |
| **ibid.** | "Same as above": the footnote refers to the same Act as the footnote before it. | "Subs. by s. 2, ibid." |
| **C.O.** | Constitution Order, an order issued by the President under the Constitution. | C.O. 272 (Jammu and Kashmir, 2019) |

The PDF marks amendments inside the text with a footnote number and square brackets. For example, `²[21A. Right to education.—…]` means "everything in these brackets was changed. See footnote 2 for what, by whom and when." Three asterisks, `***`, mark words that were removed.

---

## The files in each run

Three data files describe the same text from different angles:

- **`provisions.jsonl`** holds the law itself.
- **`amendments.jsonl`** holds its history and status.
- **`chunks.jsonl`** holds what search reads.

**`report.json`** says whether the run can be trusted. Each `.jsonl` file has one JSON object per line.

The examples below come from `constitution/pdf32-283/` and are trimmed. The Acts' files have exactly the same shape.

### `provisions.jsonl`: the law, one row per unit (2,522 rows)

Each row is one piece of the Constitution: a Part, chapter, subheading, article, clause, sub-clause, item, proviso or Explanation. The rows form a tree through `parent`, and `seq` gives the reading order.

```json
{
  "id": "COI/art/21A",
  "kind": "article",
  "parent": "COI/part/III/heading/right-to-freedom",
  "citation": "COI Art. 21A",
  "heading": "Right to education",
  "text": "The State shall provide free and compulsory education to all children of the age of six to fourteen years in such manner as the State may, by law, determine.",
  "text_marked": "{2}[21A. Right to education.—The State shall provide free and compulsory education … determine.]",
  "status": "in_force",
  "footnotes": ["COI/fn/42/2"],
  "pending_notes": [],
  "pages": {"pdf": [42, 42], "printed": [11, 11]},
  "as_of": "2024-05-01",
  "in_force_from": null
}
```

- `id` is the permanent key. `citation` is what the model writes and the user sees.
- `text` is the clean current wording. `text_marked` is the exact source, with footnote markers `{n}`, amendment brackets and `***`.
- `pages.printed` is the page number in the printed book, so anyone can check the text against it.
- `as_of` and `source_sha256` say which edition and exactly which file the text came from.
- `in_force_from` is the date this text took effect: the Act's commencement date (1 July 2024 for the BNS, BNSS and BSA), or a later w.e.f. date from an amendment. It is `null` for text that isn't law, and for the whole Constitution, whose provisions took effect on many dates that the PDF doesn't always print.

**How the project uses it (planned features from the spec):**

- **Section lookup:** typing "Art. 22(2)" returns this row's text directly, with no AI model involved.
- **Citation check:** every citation in an answer must exist here with `status: in_force`, or it is removed before the answer is shown. This is how LegalEase avoids made-up citations.
- **Showing sources:** a cited clause is shown with its exact text, its page and "law as of 1 May 2024".
- **Evals:** the gold answers in the test sets point at these `id`s.

**Tables.** A table inside a section, such as the two lists of compoundable offences in BNSS s. 359, is one row of kind `table` under its sub-section. Its `text` has one line per table row, with cells separated by ` | `, in the order the PDF prints them, including the caption, the header and India Code's "1 | 2 | 3" column-number row (repeated where the table crosses a page):

```text
TABLE
Offence | Section of the Bharatiya Nyaya Sanhita, 2023 applicable | Person by whom offence may be compounded
1 | 2 | 3
Theft. | 303(2) | The owner of the property stolen.
```

### `amendments.jsonl`: what changed, when, and whether it's in force (492 rows)

One row per footnote, read into fields. `raw` keeps the original footnote text, so any field can be checked against it.

```json
{
  "id": "COI/fn/42/2",
  "kind": "amendment",
  "provisions": ["COI/art/21A"],
  "action": "inserted",
  "instrument": "Constitution (Eighty-sixth Amendment) Act, 2002",
  "amendment_no": 86,
  "section": "2",
  "wef": "2010-04-01",
  "pending": false,
  "struck_down": false,
  "raw": "Ins. by the Constitution (Eighty-sixth Amendment) Act, 2002, s. 2 (w.e.f. 1-4-2010)."
}
```

**How the project uses it:**

- **Safety:** this file is where the parser learns that the two-month version of Art. 22(4) was never brought into force, and that Art. 371D(5) was struck down. Without it, the app could present text that isn't law as law.
- **Trust in citations:** a cited clause can show "inserted by the 86th Amendment, in force from 1 April 2010".
- **Advocate questions:** "What did this replace, and since when?"

It is not searched, because footnotes are not law. It only explains and qualifies the provisions.

### `chunks.jsonl`: what the search index stores (769 rows)

Self-contained passages: a breadcrumb that says where the passage sits, then the text. Each one carries the `citation` it should be cited as and the `provisions` it covers. Short articles are one chunk; long ones are split by clause.

```json
{
  "id": "COI/chunk/art/21",
  "citation": "COI Art. 21",
  "provisions": ["COI/art/21"],
  "text": "Constitution of India › Part III — Fundamental Rights › Right to Freedom › Art. 21 — Protection of life and personal liberty\n\nNo person shall be deprived of his life or personal liberty except according to procedure established by law.",
  "pages": {"pdf": [42, 42], "printed": [11, 11]},
  "as_of": "2024-05-01",
  "in_force_from": null
}
```

A chunk's `in_force_from` is the latest date among the provisions it covers.

**How the project uses it:**

- **Hybrid search:** each chunk will be embedded (bge-m3) and indexed for keyword search, and the two rankings combined. The breadcrumb helps a question match even when it doesn't use the article's own words.
- **Citation tags:** `citation` tells the model exactly which tag to write.
- **Checks and evals:** `provisions` lets the citation check confirm that a passage covers what was cited, and lets the retrieval eval score results against gold answers.

Chunks are built only from provisions that are currently law. Omitted, not-yet-in-force and struck-down text is never searchable. Chunks are derived from provisions, so the chunk size can change without parsing the PDF again.

### `report.json`: the verdict on the run

This isn't legal data. It holds the source file and its hash, the pages read, `passed: true/false`, and the result of every check. Among them:

- the article list matches the book's contents pages
- every footnote is linked
- no text was lost
- for an Act, every section matches a second, independent extraction of the PDF (`pdftotext -bbox -raw`) character for character, spaces included (`wording`)
- for an Act, 20 randomly drawn sections were compared by eye with the printed page (`wording_sample`, the spec's ingestion gate)
- for an Act, the commencement date matches the footnote to s. 1 (`commencement`)

The spec makes this a hard gate: nothing downstream starts until it passes. Rerun after any parser change and compare reports to catch regressions.

### For people, not the app

- **`review.md`** is the whole text laid out for reading: the check results, the text by Part and article, the amendment notes under each article, and the known problems in the source PDF.
- **`debug/pages.jsonl`** shows each PDF page after cleanup and before parsing. Use it to tell whether a mistake came from reading the PDF or from structuring it.

---

## Status: what counts as law today

Every provision has a `status`. Only `in_force` text is searchable.

| Status | Meaning | Example |
| --- | --- | --- |
| `in_force` | Current law. | Art. 21 |
| `omitted` | Removed by an amendment; only a note remains. | Art. 31 (right to property) |
| `pending` | Printed in the text, but not brought into force yet. | Arts. 330A, 332A, 334A (women's reservation, 106th Amendment); BNS 106(2), the "hit and run" offence, which its commencement notification left out |
| `void` | Struck down by the Supreme Court. | Art. 371D(5) |

**Words inside an in-force clause can also be pending.** For example, "Tamil Nadu" in Art. 168(1)(a). The clause stays `in_force` and lists the note in `pending_notes`. The same applies when a change to an in-force clause has not been brought into force, as with the 44th Amendment's replacement for Art. 22(4). The current text stays, and the future wording sits in that note's `new_text`.

## How the files fit together on a question

1. A user asks: "Can police hold me for more than 24 hours?"
2. Search ranks **chunks**, and the model answers citing `[COI Art. 22(2)]`.
3. The citation check looks up **provisions**: the citation exists and is in force, so it stays.
4. The app shows the exact text with "p. 12, law as of 1 May 2024".
5. **Amendments** flag any change to that clause that is not yet in force.

`backend/app/load.py` loads these files into Postgres (`uv --directory backend run python -m app.load`). Provisions and amendments become two tables. Chunks become a third, with a vector column (bge-m3) for meaning-based search and a generated text-search column for keyword search. The schema is `backend/db/corpus.sql`.

## What is not included yet

**The Acts' schedules.** The BNSS's First Schedule (PDF 175–221) classifies every offence: cognizable or not, bailable or not, and which court tries it. Its Second Schedule (PDF 222–281) is forms (summons, warrants, bonds). The BSA's Schedule is the certificate for electronic records under s. 63(4)(c). None is parsed yet: each run stops at the first schedule heading. The First Schedule is the one to add first, because bail questions depend on it. It is a six-column table that would need `ingest/acts/tables.py` extended, and its BNS 106(2) entry is not in force.

**The Constitution's schedules.** PDF pages 284–402 hold the twelve Schedules and three Appendices, and they are not ingested. The v1 corpus needs only Arts. 19, 21, 22, 32 and 39A, and none of them depends on a schedule. Every run's `report.json` records where it stopped. The Seventh Schedule (Union, State and Concurrent Lists) would be the first to add, if the eval questions start needing it.

Some problems are in the PDF itself and can't be fixed by parsing. Each was checked by hand and is listed in `ingest/constitution/known_issues.py`, and summarised in `review.md`. They include:

- footnotes printed without a number
- brackets the PDF never closes
- one article with no heading
