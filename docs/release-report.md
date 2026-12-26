# Release report

December 26, 2026

## What changed

The Got Tea? Kenedy site is now The People's Business, and it covers all of Texas.

| | Old site | This version |
|---|---|---|
| Guides | 37 | 39 |
| Answers | 385 | 406 |
| County pages | 1 | 254 |
| Government offices listed | Karnes County | 2,068 |
| Taxing governments listed | Karnes County | 4,808 |
| Official documents linked | A few | 70, in seven counties |
| Problem finder | None | 16 problems, 66 answers |
| Letters | Partly in guides | 26, each on its own page |
| Courses | None | 8 |
| County officers named | None | 1,750 |
| Free legal help | One answer | A full page, and the right office on every county page |

No answer was dropped. Every old answer has a new home, and Karnes County details moved into local notes that show when a reader is in Karnes County or has not picked a county. Four questions got new wording for a statewide reader. All 51 old addresses still work. See the [address map](url-map.md).

## Second release, December 26, 2026

- **Action packet.** Any of the 66 problem finder answers can become a document with steps, a letter, the law, a contact log and a proof list. It is made on the reader's device. Text is in `static/packet.js`.
- **Benefits finder.** Programs are in `content/benefits.txt`. Each one points to a guide answer, and its legal sources come from that answer.
- **Who can make them fix it.** 17 offices, in `content/oversight.txt`. Each profile was checked against the agency's own pages or the statute.
- **Law watch.** The build lists every answer with a number or date set by Texas law, so they can be checked after the 2027 session.
- **Other sites.** 13 outside sites, with what each is good for.
- **Outside links.** 1,810 were tested on GitHub. Most of the 157 flagged were sites that turn away automated visits. 27 office and county links that no longer work are listed in `data/dead-links.json` and left out of the pages.

## What was tested

| Check | Result |
|---|---|
| Data against its rules, 15,785 internal links | 0 errors |
| Browser tests: every tool, search, finder, letters, courses, old addresses | 57 of 57 passed |
| Accessibility, 43 pages at two widths, automated WCAG 2.2 A and AA rules | 0 problems left |
| Requests to other websites from any page | None |
| Reading level | No tested page above eighth grade |

Automated tools catch only part of what makes a page hard to use. Before launch, ask someone who uses a screen reader to try the finder, a letter and a county page.

## What was checked against sources, and what was not

- **Texas laws.** The sections cited in the guides were read on the Legislature's website on December 22, 2026. The laws behind the two new guides were read on December 23. No lawyer has reviewed any of it.
- **Federal rules, state agency rules and court cases.** Not all were read again for this version.
- **County offices.** They come from the Comptroller's directory and the Secretary of State's list on December 23, 2026. For seven counties we also read the county's own site. Nobody has called the numbers.
- **Documents.** We saw each link on the county's website. We did not check the numbers inside.
- **Outside links.** Tested on December 26, 2026. The weekly report on GitHub tests them again.
- **GitHub workflows.** All three have run on GitHub without errors.

## Known limits

1. 247 counties have only key offices and a list of taxing governments. They do not have local notes, city halls or documents.
2. 728 offices have no phone number because the state's lists leave it out. This is most common for judges, treasurers and sheriffs.
3. 84 office listings were last updated by the state four or more years ago.
4. Seven counties have no confirmed website: Brazos, Coryell, Galveston, Harris, Jefferson, Travis and Wood.
5. The Secretary of State lists the Harris County sheriff at an address in Athens, which is in Henderson County. We left it out.
6. City hall details for Karnes City, Runge and Falls City come from public directories. Call to confirm them.
7. The library links to documents and does not keep copies. A link breaks if a county moves the file.
8. 150 of the 1,900 county offices with an elected officer have no name, because more than one person ran and we could not confirm the official result. They are in 70 counties. Ten more names rest on news reports of unofficial counts, and the pages say so.
9. 1,636 names rest on being the only candidate on the certified ballot. A write-in win, a resignation or an appointment could change one.
10. No investigation has been published. The section explains how one will work.
11. The site is in English only.
12. Concerns arrive by regular email. The site cannot take tips securely and says so.

## Parts of the spec handled another way

| The spec asked for | This version | Why |
|---|---|---|
| Cream background, all-capitals stacked nameplate, dots between the four pillars | White page, one large nameplate, no pillar line | That mix is a very common look for AI-made sites |
| A framework such as Astro | The Python builder the site already had | Nothing to install or patch. [More](architecture.md) |
| A research section with reports | A short page on what we plan to study and how | There are no finished studies, and we will not post placeholders |
| Fingerprints for stored documents | The field exists and is empty | We link to files and do not store them yet |

## Legal citations

All 406 answers link to a legal source, and 405 of them cite a statute, rule, court case or constitution. The other one is a history story. Each letter, tool, course and problem finder answer now lists its laws too. The site says on every guide, letter and tool that it is not a substitute for the advice of an attorney. That wording follows Texas Government Code Section 81.101(c).
