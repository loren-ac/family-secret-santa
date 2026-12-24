# Family Secret Santa

A small website where each person signs up, saves who they have for Secret Santa, and looks it up any time during the year. It runs on Cloudflare Workers with a D1 database.

[![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/loren-ac/family-secret-santa)

After it deploys, open the site and sign up first. The first account becomes the organizer and gets the link to send to everyone else.

The organizer can see who has saved an answer, but the site never shows them what it is. Answers are not encrypted, so anyone with access to the database can read them.
