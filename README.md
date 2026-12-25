# Family Secret Santa

A small website where each person signs up, saves who they have for Secret Santa, and looks it up any time during the year. It runs on Cloudflare Workers with a D1 database. Every push to `main` updates the live site.

- `page.html`: the page people see
- `stage.txt`: the moving scene (camera, snow, smoke, firelight)
- `worker.js`: accounts, answers and the database
- `public/s1/`: the finished pictures. If you change them, use a new folder name so phones don't show old copies
- `spots.json`: where the chimney, fire, elephant and so on are in each picture
- `scenes/`: the 3D models, written in Python for Blender (`pip install bpy`)

One window lights up for each person who has saved an answer. The first account to sign up is the organizer. The organizer can see who has saved an answer, but the site never shows them what it is. Answers are not encrypted, so anyone with access to the database can read them.
