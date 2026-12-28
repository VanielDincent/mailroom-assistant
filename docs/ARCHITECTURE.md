# Design

## The whole picture

![How a letter moves through the program](diagrams/1-overview.png)

Purple is AI, blue is ordinary code, and orange is a person.

A letter goes through four stages:

1. **Read.** Claude looks at the scan and fills in a fixed form: client, employee, deadline, website, access code and so on.
2. **Sort.** Plain rules choose one of four routes: review, portal, mail or file.
3. **Fetch.** For portal letters, a script signs in and downloads the document.
4. **Report.** Everything is listed on one page, with the letters that need a person first.

## The sorting rules

![The sorting rules as a flowchart](diagrams/2-sorting-rules.png)

When in doubt, the answer is always "review".

## Signing in to a portal

![How one group of letters is fetched](diagrams/3-portal-sign-in.png)

## Why it's built this way

| Decision | Reason | What was given up |
|---|---|---|
| AI only reads. It doesn't sort or sign in. | Rules give the same answer every time, cost nothing and can be checked by a person who doesn't code. | New situations need a new rule. |
| Claude fills in a fixed form. | The rest of the program always gets the same fields. | A new detail means changing the form. |
| Claude reports what it can't read. | A missing access code is a small delay. A wrong one is a mistake nobody notices. | More letters go to a person. |
| Only websites on the approved list are visited. | A scam letter can't lead the program to a fake site. | New portals must be added by hand. |
| Letters are grouped by portal and client. | Each client has its own login, so this is the fewest sign-ins possible. | None for this size. |
| A script controls the browser, not an AI agent. | The steps are the same every time, and passwords stay away from the AI. | If a portal changes its page, the script must be updated. |
| Nothing is submitted automatically. | A wrong response could cost a client money or a missed appeal. | A person still sends the responses. |

## What this demo doesn't show

- The three practice portals work the same way. Real ones all differ, so each would need its own sign-in steps.
- Real portals may use security codes, CAPTCHAs or terms that don't allow automation.
- The practice letters are typed and tidy. Real mail includes handwriting, several pages and poor scans.
- A letter can be misread without Claude noticing. The score measures how often that happens on practice letters only.

## Before using it on real mail

1. **Get written approval** from the company, and check each portal's terms.
2. **Ask about SIDES first.** Many states already exchange claim information electronically through it. Automate only what it doesn't cover.
3. **Move the logins** from `portals.json` to the company's password manager. The passwords here are for practice only.
4. **Review data handling.** Letters contain personal information and would be sent to Anthropic. The model used here, Claude Opus 5.6, requires requests to be kept for 30 days, so the company must agree to that or choose another model.
5. **Keep a record** of who or what opened each document and when.
6. **Test on a sample** of real letters next to the current process, and compare the mistakes and the time taken.
