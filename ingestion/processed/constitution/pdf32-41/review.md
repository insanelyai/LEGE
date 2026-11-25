# Constitution of India: ingestion, PDF pages 32–41

Source `data/constitution/the constitution of india.pdf` (sha256 `819ba7adc5e5…`), text as on 1 May 2024. Pages used: PDF 32–42 (printed 1–11).

## Gate

| Check | Result | Detail |
| --- | --- | --- |
| `contents_match` | ✅ pass | 20 articles parsed, 20 listed in the contents for Art. 1–19 |
| `structure_match` | ✅ pass | 3 Parts, 0 chapters, 3 subheadings match the contents |
| `contents_titles` | ✅ pass | 20 of 20 headings match the contents word for word |
| `coverage` | ✅ pass | all 15,104 body characters land in exactly one provision, in order |
| `markers_resolved` | ✅ pass | 26 markers, 0 without a footnote |
| `footnotes_used` | ✅ pass | 24 footnotes; 0 printed without a number, linked by hand |
| `brackets_balanced` | ✅ pass | 0 unexpected; 0 brackets the PDF itself never closes (listed in known_issues) |
| `footnote_fields` | ✅ pass | 24 of 24 amendment notes parsed into action, Act and date; 0 are references or case law |
| `page_labels` | ✅ pass | page numbers and running-header Part agree on 11 pages |
| `hidden_text_removed` | ℹ️ info | 1 invisible spans dropped |
| `fonts_known` | ✅ pass | every font has a known role |
| `run_on` | ℹ️ info | read PDF 42 to finish Art. 19; stopped at Art. 20 on PDF page 42 |
| `parser_warnings` | ✅ pass | 0 paragraphs or lines the parser placed by fallback rules |

**Counts:** 1 document, 1 preamble, 3 parts, 20 articles, 33 clauses, 26 subclauses, 3 provisos, 3 explanations, 1 para, 4 items, 3 subheadings; 24 amendment notes; 37 search chunks.

## Things to look at

**`hidden_text_removed`**
- PDF 34: white text '1' at x=559, y=373

## How to read the text below

- Text is the **current law**: footnote markers, amendment brackets and `***` omission marks are removed. The exact source, with them, is `text_marked` in `provisions.jsonl`.
- `⟨p2 n1⟩` points to footnote 1 on printed page 2. Its details are listed under the article.
- ~~Struck-through~~ provisions are not current law: omitted by amendment, inserted but not yet in force (`pending`), or declared void by the Supreme Court. They stay in `provisions.jsonl` with that `status` but are left out of the search chunks.

## Known problems in the source PDF

Each was checked by hand and is handled explicitly; anything not listed here fails the gate.

- **Footnote without a number**, PDF 43: “Cl. (4) shall stand substituted…” → `COI/art/22/cl/4` (44th Amendment, s. 3(a): not yet in force)
- **Footnote without a number**, PDF 44: “Sub-clause (a) shall stand omitted…” → `COI/art/22/cl/7/sub/a` (44th Amendment, s. 3(b)(i): not yet in force)
- **Footnote without a number**, PDF 44: “Sub-clause (b) shall stand re-lettered…” → `COI/art/22/cl/7/sub/b` (44th Amendment, s. 3(b)(ii): not yet in force)
- **Footnote without a number**, PDF 44: “Sub-clause (c) shall stand re-lettered…” → `COI/art/22/cl/7/sub/c` (44th Amendment, s. 3(b)(iii): not yet in force)
- **Footnote without a number**, PDF 44: “Sub-clause (a) of clause (4) shall stand substituted…” → `COI/art/22/cl/7/sub/c` (44th Amendment, s. 3(b)(iii) changes the words in (c): not yet in force)
- **Footnote without a number**, PDF 86: “The brackets and words…” → `COI/art/118` (lapsed 42nd Amendment wording; the PDF does not show which clause)
- **Footnote without a number**, PDF 126: “The brackets and words…” → `COI/art/208` (lapsed 42nd Amendment wording; the PDF does not show which clause)
- **Footnote without a number**, PDF 142: “Omitted by the Constitution (Seventh Amendment)…” → `COI/part/VII` (Part VII omitted as a whole)
- **Footnote without a number**, PDF 262: “In exercise of the powers conferred by clause (3) of article 370 read with…” → `COI/art/370` (2019 declaration under art. 370(3))
- **Footnote without a number**, PDF 263: “See Appendix II…” → `COI/art/370` (cross-reference; the PDF does not show which clause)
- **Footnote without a number**, PDF 271: “In P. Sambamurthy…” → `COI/art/371D/cl/5` (Supreme Court declared cl. (5) and its proviso void)
- **Footnote without a number**, PDF 274: “See the Constitution (Removal of Difficulties) Order No. XI…” → `COI/art/371F` (cross-reference; the PDF does not show which clause)
- **Footnote without a number**, PDF 277: “See the Adaptation of Laws Order, 1950…” → `COI/art/372` (cross-reference; the PDF does not show which clause)
- **Status set by hand**: `COI/part/VII` is `omitted` (PDF 142: Part VII omitted by the Constitution (Seventh Amendment) Act, 1956)
- **Status set by hand**: `COI/art/371D/cl/5` is `void` (P. Sambamurthy v. State of Andhra Pradesh (1987) 1 SCC 362, per the note on PDF 271)
- **No heading in the text**: Art. 238 (Part VII was omitted as a whole; PDF 142 prints only the Part heading, with no Art. 238)
- **Bracket never closed**: `COI/art/81` (Art. 81 is wrapped in [ … but the article ends “census.]]”, one ] short)
- **Bracket never closed**: `COI/art/170` (Art. 170 is wrapped in [ … with no closing ])
- **Bracket never closed**: `COI/art/170/cl/3/proviso/2` (second proviso to Art. 170(3) opens [ and never closes it)
- **Bracket never closed**: `COI/art/194/cl/3` (Art. 194(3) opens [ before “(3)” with no closing ])
- **Bracket never closed**: `COI/art/226` (Art. 226 is wrapped in [ … with no closing ])
- **Bracket never closed**: `COI/part/IX` (“[PART IX” is never closed (Parts IXA and IXB do close theirs))
- **Bracket never closed**: `COI/art/286/cl/2` (Art. 286(2) opens [ with no closing ])
- **Bracket never closed**: `COI/art/352/cl/9` (Art. 352(9) opens [ with no closing ])
- **Bracket never closed**: `COI/art/370` (Art. 370 is wrapped in [ … with no closing ])
- **Contents and body headings differ**: Art. 232 (contents describe the substitution; the body keeps the old heading “Interpretation”)
- **Contents and body headings differ**: Art. 268A (body: “collected and appropriated by the Union and the States”; contents drop “and appropriated”)
- **Contents and body headings differ**: Art. 371J (body: “with respect to State of Karnataka”; contents: “to the State of Karnataka”)

---

## Preamble · p. 1 (PDF 32) · `COI/preamble`

> WE, THE PEOPLE OF INDIA, having solemnly resolved to constitute India into a SOVEREIGN SOCIALIST SECULAR DEMOCRATIC REPUBLIC and to secure to all its citizens:
> JUSTICE, social, economic and political;
> LIBERTY of thought, expression, belief, faith and worship;
> EQUALITY of status and of opportunity;
> and to promote among them all
> FRATERNITY assuring the dignity of the individual and the unity and integrity of the Nation;
> IN OUR CONSTITUENT ASSEMBLY this twenty-sixth day of November, 1949, do HEREBY ADOPT, ENACT AND GIVE TO OURSELVES THIS CONSTITUTION. ⟨p1 n1⟩ ⟨p1 n2⟩

- ⟨p1 n1⟩ **substituted** by Constitution (Forty-second Amendment) Act, 1976, s. 2 · replacing “SOVEREIGN DEMOCRATIC REPUBLIC” · w.e.f. 1977-01-03 · applies to `COI/preamble`
  - source: *Subs. by the Constitution (Forty-second Amendment) Act, 1976, s.2, for "SOVEREIGN DEMOCRATIC REPUBLIC" (w.e.f. 3-1-1977).*
- ⟨p1 n2⟩ **substituted** by Constitution (Forty-second Amendment) Act, 1976, s. 2 *(ibid.)* · replacing “Unity of the Nation” · w.e.f. 1977-01-03 · applies to `COI/preamble`
  - source: *Subs. by s. 2, ibid., for "Unity of the Nation" (w.e.f. 3-1-1977).*

## Part I — The Union and its Territory · p. 2 (PDF 33) · `COI/part/I`

#### Art. 1 — Name and territory of the Union · p. 2 (PDF 33) · `COI/art/1`

- **(1)** India, that is Bharat, shall be a Union of States. · `COI/art/1/cl/1`
- **(2)** The States and the territories thereof shall be as specified in the First Schedule. ⟨p2 n1⟩ · `COI/art/1/cl/2`
- **(3)** The territory of India shall comprise— · `COI/art/1/cl/3`
  - **(a)** the territories of the States; · `COI/art/1/cl/3/sub/a`
  - **(b)** the Union territories specified in the First Schedule; and ⟨p2 n2⟩ · `COI/art/1/cl/3/sub/b`
  - **(c)** such other territories as may be acquired. · `COI/art/1/cl/3/sub/c`

Amendment notes:

- ⟨p2 n1⟩ **substituted** by Constitution (Seventh Amendment) Act, 1956, s. 2 · replacing cl. (2) · w.e.f. 1956-11-01 · applies to `COI/art/1/cl/2`
  - source: *Subs. by the Constitution (Seventh Amendment) Act, 1956, s. 2, for cl. (2) (w.e.f. 1-11-1956).*
- ⟨p2 n2⟩ **substituted** by Constitution (Seventh Amendment) Act, 1956, s. 2 *(ibid.)* · replacing sub-clause (b) · w.e.f. 1956-11-01 · applies to `COI/art/1/cl/3/sub/b`
  - source: *Subs. by s. 2 ibid. for sub-clause (b) (w.e.f. 1-11-1956).*

#### Art. 2 — Admission or establishment of new States · p. 2 (PDF 33) · `COI/art/2`

Parliament may by law admit into the Union, or establish, new States on such terms and conditions as it thinks fit.

#### ~~Art. 2A — Sikkim to be associated with the Union~~ (omitted) · p. 2 (PDF 33) · `COI/art/2A` ⟨p2 n3⟩

Omitted by the Constitution (Thirty-sixth Amendment) Act, 1975, s. 5 (w.e.f. 26-4-1975).

Amendment notes:

- ⟨p2 n3⟩ **inserted** by Constitution (Thirty-fifth Amendment) Act, 1974, s. 2 · w.e.f. 1975-03-01 · applies to `COI/art/2A`
  - source: *Ins. by the Constitution (Thirty-fifth Amendment) Act, 1974, s. 2 (w.e.f. 1-3-1975).*

#### Art. 3 — Formation of new States and alteration of areas, boundaries or names of existing States · p. 2 (PDF 33) · `COI/art/3`

Parliament may by law—

- **(a)** form a new State by separation of territory from any State or by uniting two or more States or parts of States or by uniting any territory to a part of any State; · `COI/art/3/sub/a`
- **(b)** increase the area of any State; · `COI/art/3/sub/b`
- **(c)** diminish the area of any State; · `COI/art/3/sub/c`
- **(d)** alter the boundaries of any State; · `COI/art/3/sub/d`
- **(e)** alter the name of any State: · `COI/art/3/sub/e`
- *Proviso* Provided that no Bill for the purpose shall be introduced in either House of Parliament except on the recommendation of the President and unless, where the proposal contained in the Bill affects the area, boundaries or name of any of the States, the Bill has been referred by the President to the Legislature of that State for expressing its views thereon within such period as may be specified in the reference or within such further period as the President may allow and the period so specified or allowed has expired. ⟨p3 n1⟩ ⟨p3 n2⟩ · `COI/art/3/proviso/1`
- *Explanation I* In this article, in clauses (a) to (e), “State” includes a Union territory, but in the proviso, “State” does not include a Union territory. ⟨p3 n3⟩ · `COI/art/3/expl/I`
- *Explanation II* The power conferred on Parliament by clause (a) includes the power to form a new State or Union territory by uniting a part of any State or Union territory to any other State or Union territory. · `COI/art/3/expl/II`

Amendment notes:

- ⟨p3 n1⟩ **substituted** by Constitution (Fifth Amendment) Act, 1955, s. 2 · replacing the proviso · w.e.f. 1955-12-24 · applies to `COI/art/3/proviso/1`
  - source: *Subs. by the Constitution (Fifth Amendment) Act, 1955, s. 2, for the proviso (w.e.f. 24-12-1955).*
- ⟨p3 n2⟩ **omitted** by Constitution (Seventh Amendment) Act, 1956, s. 29 and Sch · removing “specified in Part A or Part B of the First Schedule” · w.e.f. 1956-11-01 · applies to `COI/art/3/proviso/1`
  - source: *The words and letters "specified in Part A or Part B of the First Schedule" omitted by the Constitution (Seventh Amendment) Act, 1956, s. 29 and Sch. (w.e.f. 1-11-1956).*
- ⟨p3 n3⟩ **inserted** by Constitution (Eighteenth Amendment) Act, 1966, s. 2 · w.e.f. 1966-08-27 · applies to `COI/art/3/expl/I`, `COI/art/3/expl/II`
  - source: *Ins. by the Constitution (Eighteenth Amendment) Act, 1966, s. 2 (w.e.f. 27-8-1966).*

#### Art. 4 — Laws made under articles 2 and 3 to provide for the amendment of the First and the Fourth Schedules and supplemental, incidental and consequential matters · p. 3 (PDF 34) · `COI/art/4`

- **(1)** Any law referred to in article 2 or article 3 shall contain such provisions for the amendment of the First Schedule and the Fourth Schedule as may be necessary to give effect to the provisions of the law and may also contain such supplemental, incidental and consequential provisions (including provisions as to representation in Parliament and in the Legislature or Legislatures of the State or States affected by such law) as Parliament may deem necessary. · `COI/art/4/cl/1`
- **(2)** No such law as aforesaid shall be deemed to be an amendment of this Constitution for the purposes of article 368. · `COI/art/4/cl/2`

## Part II — Citizenship · p. 4 (PDF 35) · `COI/part/II`

#### Art. 5 — Citizenship at the commencement of the Constitution · p. 4 (PDF 35) · `COI/art/5`

At the commencement of this Constitution, every person who has his domicile in the territory of India and—

- **(a)** who was born in the territory of India; or · `COI/art/5/sub/a`
- **(b)** either of whose parents was born in the territory of India; or · `COI/art/5/sub/b`
- **(c)** who has been ordinarily resident in the territory of India for not less than five years immediately preceding such commencement, · `COI/art/5/sub/c`
- *(continues)* shall be a citizen of India. · `COI/art/5/para/1`

#### Art. 6 — Rights of citizenship of certain persons who have migrated to India from Pakistan · p. 4 (PDF 35) · `COI/art/6`

Notwithstanding anything in article 5, a person who has migrated to the territory of India from the territory now included in Pakistan shall be deemed to be a citizen of India at the commencement of this Constitution if—

- **(a)** he or either of his parents or any of his grand-parents was born in India as defined in the Government of India Act, 1935 (as originally enacted); and · `COI/art/6/sub/a`
- **(b)** · `COI/art/6/sub/b`
  - **(i)** in the case where such person has so migrated before the nineteenth day of July, 1948, he has been ordinarily resident in the territory of India since the date of his migration, or · `COI/art/6/sub/b/item/i`
  - **(ii)** in the case where such person has so migrated on or after the nineteenth day of July, 1948, he has been registered as a citizen of India by an officer appointed in that behalf by the Government of the Dominion of India on an application made by him therefor to such officer before the commencement of this Constitution in the form and manner prescribed by that Government: · `COI/art/6/sub/b/item/ii`
- *Proviso* Provided that no person shall be so registered unless he has been resident in the territory of India for at least six months immediately preceding the date of his application. · `COI/art/6/proviso/1`

#### Art. 7 — Rights of citizenship of certain migrants to Pakistan · p. 4 (PDF 35) · `COI/art/7`

Notwithstanding anything in articles 5 and 6, a person who has after the first day of March, 1947, migrated from the territory of India to the territory now included in Pakistan shall not be deemed to be a citizen of India:

- *Proviso* Provided that nothing in this article shall apply to a person who, after having so migrated to the territory now included in Pakistan, has returned to the territory of India under a permit for resettlement or permanent return issued by or under the authority of any law and every such person shall for the purposes of clause (b) of article 6 be deemed to have migrated to the territory of India after the nineteenth day of July, 1948. · `COI/art/7/proviso/1`

#### Art. 8 — Rights of citizenship of certain persons of Indian origin residing outside India · p. 5 (PDF 36) · `COI/art/8`

Notwithstanding anything in article 5, any person who or either of whose parents or any of whose grand-parents was born in India as defined in the Government of India Act, 1935 (as originally enacted), and who is ordinarily residing in any country outside India as so defined shall be deemed to be a citizen of India if he has been registered as a citizen of India by the diplomatic or consular representative of India in the country where he is for the time being residing on an application made by him therefor to such diplomatic or consular representative, whether before or after the commencement of this Constitution, in the form and manner prescribed by the Government of the Dominion of India or the Government of India.

#### Art. 9 — Persons voluntarily acquiring citizenship of a foreign State not to be citizens · p. 5 (PDF 36) · `COI/art/9`

No person shall be a citizen of India by virtue of article 5, or be deemed to be a citizen of India by virtue of article 6 or article 8, if he has voluntarily acquired the citizenship of any foreign State.

#### Art. 10 — Continuance of the rights of citizenship · p. 5 (PDF 36) · `COI/art/10`

Every person who is or is deemed to be a citizen of India under any of the foregoing provisions of this Part shall, subject to the provisions of any law that may be made by Parliament, continue to be such citizen.

#### Art. 11 — Parliament to regulate the right of citizenship by law · p. 5 (PDF 36) · `COI/art/11`

Nothing in the foregoing provisions of this Part shall derogate from the power of Parliament to make any provision with respect to the acquisition and termination of citizenship and all other matters relating to citizenship.

## Part III — Fundamental Rights · p. 6 (PDF 37) · `COI/part/III`

### *General* · `COI/part/III/heading/general`

#### Art. 12 — Definition · p. 6 (PDF 37) · `COI/art/12`

In this Part, unless the context otherwise requires, “the State” includes the Government and Parliament of India and the Government and the Legislature of each of the States and all local or other authorities within the territory of India or under the control of the Government of India.

#### Art. 13 — Laws inconsistent with or in derogation of the fundamental rights · p. 6 (PDF 37) · `COI/art/13`

- **(1)** All laws in force in the territory of India immediately before the commencement of this Constitution, in so far as they are inconsistent with the provisions of this Part, shall, to the extent of such inconsistency, be void. · `COI/art/13/cl/1`
- **(2)** The State shall not make any law which takes away or abridges the rights conferred by this Part and any law made in contravention of this clause shall, to the extent of the contravention, be void. · `COI/art/13/cl/2`
- **(3)** In this article, unless the context otherwise requires,— · `COI/art/13/cl/3`
  - **(a)** “law” includes any Ordinance, order, bye-law, rule, regulation, notification, custom or usage having in the territory of India the force of law; · `COI/art/13/cl/3/sub/a`
  - **(b)** “laws in force” includes laws passed or made by a Legislature or other competent authority in the territory of India before the commencement of this Constitution and not previously repealed, notwithstanding that any such law or any part thereof may not be then in operation either at all or in particular areas. · `COI/art/13/cl/3/sub/b`
- **(4)** Nothing in this article shall apply to any amendment of this Constitution made under article 368. ⟨p6 n1⟩ · `COI/art/13/cl/4`

Amendment notes:

- ⟨p6 n1⟩ **inserted** by Constitution (Twenty-fourth Amendment) Act, 1971, s. 2 · w.e.f. 1971-11-05 · applies to `COI/art/13/cl/4`
  - source: *Ins. by the Constitution (Twenty-fourth Amendment) Act, 1971, s. 2 (w.e.f. 5-11-1971).*

### *Right to Equality* · `COI/part/III/heading/right-to-equality`

#### Art. 14 — Equality before law · p. 6 (PDF 37) · `COI/art/14`

The State shall not deny to any person equality before the law or the equal protection of the laws within the territory of India.

#### Art. 15 — Prohibition of discrimination on grounds of religion, race, caste, sex or place of birth · p. 6 (PDF 37) · `COI/art/15`

- **(1)** The State shall not discriminate against any citizen on grounds only of religion, race, caste, sex, place of birth or any of them. · `COI/art/15/cl/1`
- **(2)** No citizen shall, on grounds only of religion, race, caste, sex, place of birth or any of them, be subject to any disability, liability, restriction or condition with regard to— · `COI/art/15/cl/2`
  - **(a)** access to shops, public restaurants, hotels and places of public entertainment; or · `COI/art/15/cl/2/sub/a`
  - **(b)** the use of wells, tanks, bathing ghats, roads and places of public resort maintained wholly or partly out of State funds or dedicated to the use of the general public. · `COI/art/15/cl/2/sub/b`
- **(3)** Nothing in this article shall prevent the State from making any special provision for women and children. · `COI/art/15/cl/3`
- **(4)** Nothing in this article or in clause (2) of article 29 shall prevent the State from making any special provision for the advancement of any socially and educationally backward classes of citizens or for the Scheduled Castes and the Scheduled Tribes. ⟨p7 n1⟩ · `COI/art/15/cl/4`
- **(5)** Nothing in this article or in sub-clause (g) of clause (1) of article 19 shall prevent the State from making any special provision, by law, for the advancement of any socially and educationally backward classes of citizens or for the Scheduled Castes or the Scheduled Tribes in so far as such special provisions relate to their admission to educational institutions including private educational institutions, whether aided or unaided by the State, other than the minority educational institutions referred to in clause (1) of article 30. ⟨p7 n2⟩ · `COI/art/15/cl/5`
- **(6)** Nothing in this article or sub-clause (g) of clause (1) of article 19 or clause (2) of article 29 shall prevent the State from making,— ⟨p7 n3⟩ · `COI/art/15/cl/6`
  - **(a)** any special provision for the advancement of any economically weaker sections of citizens other than the classes mentioned in clauses (4) and (5); and · `COI/art/15/cl/6/sub/a`
  - **(b)** any special provision for the advancement of any economically weaker sections of citizens other than the classes mentioned in clauses (4) and (5) in so far as such special provisions relate to their admission to educational institutions including private educational institutions, whether aided or unaided by the State, other than the minority educational institutions referred to in clause (1) of article 30, which in the case of reservation would be in addition to the existing reservations and subject to a maximum of ten per cent. of the total seats in each category. · `COI/art/15/cl/6/sub/b`
  - *Explanation* For the purposes of this article and article 16, "economically weaker sections" shall be such as may be notified by the State from time to time on the basis of family income and other indicators of economic disadvantage. · `COI/art/15/cl/6/expl/1`

Amendment notes:

- ⟨p7 n1⟩ **added** by Constitution (First Amendment) Act, 1951, s. 2 · w.e.f. 1951-06-18 · applies to `COI/art/15/cl/4`
  - source: *Added by the Constitution (First Amendment) Act, 1951, s. 2 (w.e.f. 18-6-1951).*
- ⟨p7 n2⟩ **inserted** by Constitution (Ninety-third Amendment) Act, 2005, s. 2 · w.e.f. 2006-01-20 · applies to `COI/art/15/cl/5`
  - source: *Ins. by the Constitution (Ninety-third Amendment) Act, 2005, s. 2 (w.e.f. 20-1-2006).*
- ⟨p7 n3⟩ **inserted** by Constitution (One Hundred and Third Amendment) Act, 2019, s. 2 · w.e.f. 2019-01-14 · applies to `COI/art/15/cl/6`, `COI/art/15/cl/6/sub/a`, `COI/art/15/cl/6/sub/b`, `COI/art/15/cl/6/expl/1`
  - source: *Ins. by the Constitution (One Hundred and Third Amendment) Act, 2019, s. 2 (w.e.f. 14-1-2019).*

#### Art. 16 — Equality of opportunity in matters of public employment · p. 8 (PDF 39) · `COI/art/16`

- **(1)** There shall be equality of opportunity for all citizens in matters relating to employment or appointment to any office under the State. · `COI/art/16/cl/1`
- **(2)** No citizen shall, on grounds only of religion, race, caste, sex, descent, place of birth, residence or any of them, be ineligible for, or discriminated against in respect of, any employment or office under the State. · `COI/art/16/cl/2`
- **(3)** Nothing in this article shall prevent Parliament from making any law prescribing, in regard to a class or classes of employment or appointment to an office under the Government of, or any local or other authority within, a State or Union territory, any requirement as to residence within that State or Union territory prior to such employment or appointment. ⟨p8 n1⟩ · `COI/art/16/cl/3`
- **(4)** Nothing in this article shall prevent the State from making any provision for the reservation of appointments or posts in favour of any backward class of citizens which, in the opinion of the State, is not adequately represented in the services under the State. · `COI/art/16/cl/4`
- **(4A)** Nothing in this article shall prevent the State from making any provision for reservation in matters of promotion, with consequential seniority, to any class or classes of posts in the services under the State in favour of the Scheduled Castes and the Scheduled Tribes which, in the opinion of the State, are not adequately represented in the services under the State. ⟨p8 n2⟩ ⟨p8 n3⟩ · `COI/art/16/cl/4A`
- **(4B)** Nothing in this article shall prevent the State from considering any unfilled vacancies of a year which are reserved for being filled up in that year in accordance with any provision for reservation made under clause (4) or clause (4A) as a separate class of vacancies to be filled up in any succeeding year or years and such class of vacancies shall not be considered together with the vacancies of the year in which they are being filled up for determining the ceiling of fifty per cent. reservation on total number of vacancies of that year. ⟨p8 n4⟩ · `COI/art/16/cl/4B`
- **(5)** Nothing in this article shall affect the operation of any law which provides that the incumbent of an office in connection with the affairs of any religious or denominational institution or any member of the governing body thereof shall be a person professing a particular religion or belonging to a particular denomination. · `COI/art/16/cl/5`
- **(6)** Nothing in this article shall prevent the State from making any provision for the reservation of appointments or posts in favour of any economically weaker sections of citizens other than the classes mentioned in clause (4), in addition to the existing reservation and subject to a maximum of ten per cent. of the posts in each category. ⟨p9 n1⟩ · `COI/art/16/cl/6`

Amendment notes:

- ⟨p8 n1⟩ **substituted** by Constitution (Seventh Amendment) Act, 1956, s. 29 and Sch · replacing “under any State specified in the First Schedule or any local or other authority within its territory, any requirement as to residence within that State” · w.e.f. 1956-11-01 · applies to `COI/art/16/cl/3`
  - source: *Subs. by the Constitution (Seventh Amendment) Act, 1956, s. 29 and Sch., for "under any State specified in the First Schedule or any local or other authority within its territory, any requirement as to residence within that State" (w.e.f. 1-11-1956).*
- ⟨p8 n2⟩ **inserted** by Constitution (Seventy-seventh Amendment) Act, 1995, s. 2 · w.e.f. 1995-06-17 · applies to `COI/art/16/cl/4A`
  - source: *Ins. by the Constitution (Seventy-seventh Amendment) Act, 1995, s. 2 (w.e.f. 17-6-1995).*
- ⟨p8 n3⟩ **substituted** by Constitution (Eighty-fifth Amendment) Act, 2001, s. 2 · replacing certain words · w.e.f. 1995-06-17 (retrospective) · applies to `COI/art/16/cl/4A`
  - source: *Subs. by the Constitution (Eighty-fifth Amendment) Act, 2001, s. 2, for certain words (retrospectively) (w.e.f. 17-6-1995).*
- ⟨p8 n4⟩ **inserted** by Constitution (Eighty-first Amendment) Act, 2000, s. 2 · w.e.f. 2000-06-09 · applies to `COI/art/16/cl/4B`
  - source: *Ins. by the Constitution (Eighty-first Amendment) Act, 2000, s. 2 (w.e.f. 9-6-2000).*
- ⟨p9 n1⟩ **inserted** by Constitution (One Hundred and Third Amendment) Act, 2019, s. 3 · w.e.f. 2019-01-14 · applies to `COI/art/16/cl/6`
  - source: *Ins. by the Constitution (One Hundred and Third Amendment) Act, 2019, s. 3 (w.e.f. 14-1-2019).*

#### Art. 17 — Abolition of Untouchability · p. 9 (PDF 40) · `COI/art/17`

“Untouchability” is abolished and its practice in any form is forbidden. The enforcement of any disability arising out of “Untouchability” shall be an offence punishable in accordance with law.

#### Art. 18 — Abolition of titles · p. 9 (PDF 40) · `COI/art/18`

- **(1)** No title, not being a military or academic distinction, shall be conferred by the State. · `COI/art/18/cl/1`
- **(2)** No citizen of India shall accept any title from any foreign State. · `COI/art/18/cl/2`
- **(3)** No person who is not a citizen of India shall, while he holds any office of profit or trust under the State, accept without the consent of the President any title from any foreign State. · `COI/art/18/cl/3`
- **(4)** No person holding any office of profit or trust under the State shall, without the consent of the President, accept any present, emolument, or office of any kind from or under any foreign State. · `COI/art/18/cl/4`

### *Right to Freedom* · `COI/part/III/heading/right-to-freedom`

#### Art. 19 — Protection of certain rights regarding freedom of speech, etc. · p. 9 (PDF 40) · `COI/art/19`

- **(1)** All citizens shall have the right— · `COI/art/19/cl/1`
  - **(a)** to freedom of speech and expression; · `COI/art/19/cl/1/sub/a`
  - **(b)** to assemble peaceably and without arms; · `COI/art/19/cl/1/sub/b`
  - **(c)** to form associations or unions or co-operative societies; ⟨p9 n2⟩ · `COI/art/19/cl/1/sub/c`
  - **(d)** to move freely throughout the territory of India; · `COI/art/19/cl/1/sub/d`
  - **(e)** to reside and settle in any part of the territory of India; and ⟨p10 n1⟩ · `COI/art/19/cl/1/sub/e`
  - ~~(f) omitted~~ ⟨p10 n2⟩ · `COI/art/19/cl/1/sub/f`
  - **(g)** to practise any profession, or to carry on any occupation, trade or business. · `COI/art/19/cl/1/sub/g`
- **(2)** Nothing in sub-clause (a) of clause (1) shall affect the operation of any existing law, or prevent the State from making any law, in so far as such law imposes reasonable restrictions on the exercise of the right conferred by the said sub-clause in the interests of the sovereignty and integrity of India, the security of the State, friendly relations with foreign States, public order, decency or morality, or in relation to contempt of court, defamation or incitement to an offence. ⟨p10 n3⟩ ⟨p10 n4⟩ · `COI/art/19/cl/2`
- **(3)** Nothing in sub-clause (b) of the said clause shall affect the operation of any existing law in so far as it imposes, or prevent the State from making any law imposing, in the interests of the sovereignty and integrity of India or public order, reasonable restrictions on the exercise of the right conferred by the said sub-clause. ⟨p10 n4⟩ · `COI/art/19/cl/3`
- **(4)** Nothing in sub-clause (c) of the said clause shall affect the operation of any existing law in so far as it imposes, or prevent the State from making any law imposing, in the interests of the sovereignty and integrity of India or public order or morality, reasonable restrictions on the exercise of the right conferred by the said sub-clause. ⟨p10 n4⟩ · `COI/art/19/cl/4`
- **(5)** Nothing in sub-clauses (d) and (e) of the said clause shall affect the operation of any existing law in so far as it imposes, or prevent the State from making any law imposing, reasonable restrictions on the exercise of any of the rights conferred by the said sub-clauses either in the interests of the general public or for the protection of the interests of any Scheduled Tribe. ⟨p10 n5⟩ · `COI/art/19/cl/5`
- **(6)** Nothing in sub-clause (g) of the said clause shall affect the operation of any existing law in so far as it imposes, or prevent the State from making any law imposing, in the interests of the general public, reasonable restrictions on the exercise of the right conferred by the said sub-clause, and, in particular, nothing in the said sub-clause shall affect the operation of any existing law in so far as it relates to, or prevent the State from making any law relating to,— ⟨p11 n1⟩ · `COI/art/19/cl/6`
  - **(i)** the professional or technical qualifications necessary for practising any profession or carrying on any occupation, trade or business; or · `COI/art/19/cl/6/item/i`
  - **(ii)** the carrying on by the State, or by a corporation owned or controlled by the State, of any trade, business, industry or service, whether to the exclusion, complete or partial, of citizens or otherwise. · `COI/art/19/cl/6/item/ii`

Amendment notes:

- ⟨p9 n2⟩ **inserted** by Constitution (Ninety-seventh Amendment) Act, 2011, s. 2 · w.e.f. 2012-02-08 · applies to `COI/art/19/cl/1/sub/c`
  - source: *Ins. by the Constitution (Ninety-seventh Amendment) Act, 2011, s. 2 (w.e.f. 8-2-2012).*
- ⟨p10 n1⟩ **inserted** by Constitution (Forty-fourth Amendment) Act, 1978, s. 2 · w.e.f. 1979-06-20 · applies to `COI/art/19/cl/1/sub/e`
  - source: *Ins. by the Constitution (Forty-fourth Amendment) Act, 1978, s. 2 (w.e.f. 20-6-1979).*
- ⟨p10 n2⟩ **omitted** by Constitution (Forty-fourth Amendment) Act, 1978, s. 2 *(ibid.)* · w.e.f. 1979-06-20 · applies to `COI/art/19/cl/1/sub/f`
  - source: *Sub-clause (f) omitted by s.2, ibid. (w.e.f. 20-6-1979).*
- ⟨p10 n3⟩ **substituted** by Constitution (First Amendment) Act, 1951, s. 3 · replacing cl. (2) · with retrospective effect · applies to `COI/art/19/cl/2`
  - source: *Subs. by the Constitution (First Amendment) Act, 1951, s. 3, for cl. (2) (with retrospective effect).*
- ⟨p10 n4⟩ **inserted** by Constitution (Sixteenth Amendment) Act, 1963, s. 2 · w.e.f. 1963-10-05 · applies to `COI/art/19/cl/2`, `COI/art/19/cl/3`, `COI/art/19/cl/4`
  - source: *Ins. by the Constitution (Sixteenth Amendment) Act, 1963, s. 2 (w.e.f. 5-10-1963).*
- ⟨p10 n5⟩ **substituted** by Constitution (Forty-fourth Amendment) Act, 1978, s. 2 · replacing “sub-clauses (d), (e) and (f)” · w.e.f. 1979-06-20 · applies to `COI/art/19/cl/5`
  - source: *Subs. by the Constitution (Forty-fourth Amendment) Act, 1978, s. 2, for "sub-clauses (d), (e) and (f)" (w.e.f. 20-6-1979).*
- ⟨p11 n1⟩ **substituted** by Constitution (First Amendment) Act, 1951, s. 3 · replacing certain words · w.e.f. 1951-06-18 · applies to `COI/art/19/cl/6`, `COI/art/19/cl/6/item/i`, `COI/art/19/cl/6/item/ii`
  - source: *Subs. by the Constitution (First Amendment) Act, 1951, s. 3, for certain words (w.e.f. 18-6-1951).*
