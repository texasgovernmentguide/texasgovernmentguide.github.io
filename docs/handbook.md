# Handbook

This is for the people who write, check and keep up the site.

## 1. Writing a guide

Guides live in `content/guides/`. One file can hold several guides. This is the format:

    slug: public-records
    group: rights
    nav: Public records
    title: You can ask to see any public record, and they have to respond.
    dek: One or two sentences on what the guide covers.
    tools: records-request, deadline-calculator
    seealso: open-meetings, follow-the-money
    ---
    ## Do they get ten days to hand over the records?
    > No. They have to give you the records promptly.
    A normal paragraph. Link like [this](open-meetings.html).
    @ GV 552.221(a) = "promptly" defined; GV 552.221(d) = written notice

    =====
    (the next guide starts here)

| Line starts with | It becomes |
|---|---|
| `##` | A question readers would ask |
| `>` | The short answer |
| `@` | The law. Code letters and section, an equals sign and a short note. Use `;` between laws |
| `1.` or `-` | A step or a list item |
| `!` | A warning |
| `~` | Words the reader can copy |
| `$` | A note for Karnes County only |
| `\|` | A table row |

Copy an existing guide when you start a new one, add its slug to the section list near the top of `builder/core.py`, and add its box in `content/guide-notes.txt`. The build stops if an answer has no short answer or no source.

Code letters for the laws are at the top of `builder/parse.py`. `GV` is the Government Code, `LG` is the Local Government Code, `TX` is the Tax Code and so on.

### House style

- Write for an eighth grade reader. Use short, whole sentences and common words.
- Open with the answer. Put the reason after it.
- Say what to do, who decides and when it is due.
- Cite a law for each rule, number and deadline. A link to a news story is not a source for a rule.
- Say when a rule has exceptions.
- Do not use slogans, long dashes, or sentences built as "it is not this, it is that."
- Do not tell a reader what will happen in their own case.

## 2. Checking a source

Use the best source you can get, in this order: the law itself, court decisions and formal rulings, official records, agency guidance, university research, news with named sources, then anything else.

1. Open the section on the Legislature's website. Do not rely on a summary or on a search result.
2. Read the whole section and look for the words "effective until" or "effective on."
3. Compare the answer to the text, one sentence at a time.
4. Check that numbers, days and names match.
5. Change `laws_checked` in `config.json` only after you have reviewed every law, not one.

For an office, use the government's own website first. Use the Comptroller's directory second and the Secretary of State's list third. If two sources disagree, call. Leave a blank if you cannot confirm it. Never guess a phone number or an address.

## 3. Adding a county in more depth

All 254 counties have key offices and a list of governments that can tax there. To move one from `directory` to `partial`:

1. Find the county's own website. Confirm it from the Comptroller's page, not a search ad.
2. Add its offices to `data/priority-offices.json`. Use the page where you saw each one as the source.
3. Add its city halls to `data/cities.json`.
4. Add budgets, audits, agendas, bids and tax notices to `data/documents.json`. Open each link before you list it.
5. Run `python3 scripts/import_counties.py`, which marks the county `partial`, then the build and the checks.
6. Open the county page and call three of the numbers.

Use `comprehensive` only when the county also has local notes, city halls and tax rates. That is set by name in `scripts/import_counties.py`. Work outward from the seven counties that are done, or go where readers ask for help.

### Names of officers

Terms start on January 1 after a November election in an even-numbered year. Put names you confirm in `data/priority-officeholders.json` and run `python3 scripts/import_officeholders.py`. Use sources in this order: the county's official canvass report, the county's website, then the state's certified ballot when only one person ran. If two people ran and you cannot find the official result, leave the name out. Do not copy names from the state's online officeholder list. In December 2026 it still showed sheriffs who had left office in 2024.

Start with the contested races. `basis` is `open` for the ones that need a winner and `reported` for the ones that rest on a news report.

## 4. Handling a concern

1. Read it. Write down the date and give it a number. Keep it in private storage and never in this repository.
2. Decide if it is about public power, money or records. If not, point the person to the problem finder.
3. Check for a conflict on our side. If the only people who could review it have a stake in it, stop.
4. Name the law or policy that applies, and the records that would show what happened.
5. Ask for those records under the Public Information Act.
6. Separate what a record shows from what a person says. Look for other explanations.
7. Ask each person or office named for a response. Give them a fair deadline and enough detail to answer.
8. Have someone with no stake check each fact against its source.
9. Publish only if the finding still holds. Print the response. Say what you could not find out.
10. Correct mistakes in the open.

Label each claim in a report with one of the six words on the site's standards page (`/about/standards/`): Concern, Documented, Disputed, Not resolved, Not supported or Official finding. If there is no independent reviewer, hold the report. Never write that a review happened if it did not.

Remove home addresses, birth dates, account numbers, health details and the names of children before you post a document.

Talk to a media lawyer before you publish a claim that a named person broke the law.

## 5. Keeping it current

| When | Do this |
|---|---|
| Each week | Read the upkeep report under the Actions tab. Fix broken links. Answer corrections. |
| Each month | Check the dates on the front page. Look for new budgets and agendas in the seven counties. |
| January | Check that each new officer took the oath. Fill in the contested races. Call the legal aid numbers. Update the exemption amounts and the holiday list. |
| June, after each session of the Legislature | Review every law. This is the big one. |
| August to October | Update tax rates in `builder/data.py` as each government adopts them. |
| Each December | Read the policies again and check that we still follow them. |

When a law changes, fix each answer that cites it. The page at `/library/laws/` shows which answers use which section. Then post the change on the corrections page.

To pass the site to someone else, give them access to the repository, the email account, the domain and this handbook.
