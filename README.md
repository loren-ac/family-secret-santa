# Family Secret Santa

A small website where each person signs up, saves who they have for Secret Santa, and looks it up any time during the year. It runs on Cloudflare Workers with a D1 database. Every push to `main` updates the live site.

- `page.html`: the page people see
- `worker.js`: accounts, answers and the database
- `art/`: the two finished drawings, outside at dusk and inside by the stove
- `drawing/`: the code that draws them. After a change, run `python3 drawing/build.py`

One window lights up for each person who has saved an answer. The first account to sign up is the organizer. The organizer can see who has saved an answer, but the site never shows them what it is. Answers are not encrypted, so anyone with access to the database can read them.
