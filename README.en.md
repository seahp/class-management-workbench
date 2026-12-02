# Classroom Management Workbench Generator

<p align="center">
  <img src="screenshots/icon.png" width="128" alt="Icon">
</p>

> A **single-file, offline classroom management workbench** generator for homeroom teachers.
> Twelve teaching modules in one HTML page — double-click to run, no internet, data stays on your own computer, built for touch screens in classrooms.

<p align="center">
  <img src="screenshots/01-seating.jpg" width="46%" alt="Seating">
  <img src="screenshots/02-points.jpg" width="46%" alt="Points">
</p>
<p align="center">
  <img src="screenshots/04-competition.jpg" width="46%" alt="Team contest">
  <img src="screenshots/03-timetable.jpg" width="46%" alt="Timetable">
</p>

## Modules

| Page | What it does |
|---|---|
| 🪑 Seating | Drag to swap seats, 3 saveable plans, weekly auto-rotation, boy-girl alternation |
| ⭐ Points | Add/deduct points (can go negative), level badges, random animal avatars |
| 🏁 Team contest | Auto-grouped by seating column, tap to complete tasks, launch a rocket when a team finishes 🚀 |
| 🧹 Duty roster | Rotating duty posts, class posts, teacher adjustments |
| 📅 Timetable | Summer / winter schedules, paste-a-table import, school rhymes |
| 📝 Homework | Four subject quadrants, per-subject font size (readable from 5 m away), row heights auto-fitted to content; a separate **📖 Past homework** page for review |
| 📜 Recitation | Built-in poem library, today's reading, random pick |
| 🧮 Math drills | Mental / vertical / mixed practice, custom question bank, exact division only |
| 📚 Vocabulary | Built-in word bank, spaced-repetition review, colour-coded flashcards |
| 🛠 Tools | Random picker, countdown timer |
| 🏆 Ranking | Today / yesterday / monthly leaderboards |
| 🎁 Reward cards | Points-to-perks card draw with album; rarity-based skewed odds shown on the page, soft pity, privilege bag |

**The interface is available in Chinese and English** — switch it in ⚙ Settings → 🌐 Interface language.
(Student names, poems, rhymes and word data are never translated.)

## Install (pick whichever is easiest)

| Route | Best for | How |
|---|---|---|
| 🌐 **Web generator** (zero install) | Teachers who don't want to install anything | Open the **[online version](https://seahp.github.io/class-management-workbench/)** or `docs/index.html` → fill in class name / student list / group count → Generate → download. Runs entirely in the browser |
| 📄 **Ready-to-use file** (simplest) | Teachers who just want it working now | Download [`examples/班级小助手-通用版.html`](examples/班级小助手-通用版.html) → double-click → ⚙ Settings → ③ paste your student list |
| 🤖 **AI assistant** | Teachers who have an AI assistant | Hand this repository to a skill-capable AI assistant (it reads `SKILL.md`) → ask it for a workbench |
| 🧑‍💻 **Source / development** | Developers | `git clone https://github.com/seahp/class-management-workbench.git` and use `scripts/customize.py` |

> All four routes produce identical files — the web generator and the Python script are verified to be **byte-for-byte identical** in output.

## Quick start

```bash
git clone https://github.com/seahp/class-management-workbench.git
cd class-management-workbench

# roster.txt: one student per line, e.g. "Alice Smith F" (F/M optional for gender-aware seating)
python3 scripts/customize.py \
  --class-name "Grade 3 Class B" \
  --names-file roster.txt \
  --cols 6 \
  --out ~/Desktop/class-workbench.html
```

Open the generated file by double-clicking it — that's it.

## ⚠️ About data storage (read this first)

- Data is stored **in the local browser** (localStorage) plus, optionally, written back into the HTML file itself.
- **Nothing is uploaded anywhere.** The program makes no network requests at all, which is why it works on offline classroom PCs.
- To move to another computer: **⬇ Export all data** (.json) or **📄 Export transfer pack**, then import on the new machine.
- **If the classroom PC has a restore card (Deep Freeze, system restore):** click **⚙ Settings → ④ → 🔗 Bind program file** once per boot. Data is then written into the HTML file, and tomorrow you just double-click it.
- Browsers require you to **re-confirm file-write permission each time a page is reloaded** — this is a browser security rule, not a bug. The app shows a one-tap **🔓 Restore write access** button when needed.

## FAQ

The app has a built-in **❓ Having trouble?** panel (top-right corner) with 12 plain-language answers covering
data storage, moving computers, restore cards, timetable switching and more.
A longer version lives in [`references/faq-for-teachers.md`](references/faq-for-teachers.md).

**I need to switch to PowerPoint — how do I hide this quickly?**
Tap **⤓** at the top: it saves, exits fullscreen and shrinks the window. Restore from the taskbar.

**Does it need internet?**
No. Zero external dependencies — fully usable offline.

**Will it look right on a classroom touch screen?**
Fonts scale with screen width (×1.8 above 2400 px), and homework font size is adjustable per subject.

## Repository layout

```
├── docs/index.html           # Web generator (GitHub Pages source)
├── SKILL.md                  # AI skill definition (full usage & customisation guide)
├── scripts/
│   ├── customize.py          # One-command generation: class name / roster / groups / timetable
│   ├── build_template.py     # Maintainer: rebuild the sanitised template
│   ├── add_i18n.py           # Maintainer: inject the Chinese/English switcher
│   ├── build_web_generator.py# Maintainer: build the single-file web generator
│   └── i18n-en.json          # UI translation dictionary (869 entries)
├── templates/                # Sanitised template + ready-to-use file + web generator
├── examples/                 # Generated examples (fictional classes)
├── references/               # Module notes / iteration rules / verification checklist / teacher FAQ
└── screenshots/
```

## Changelog

- **v2.6.0** — Homework page **auto-fits the four quadrants to their content** (an empty subject row shrinks so the busy subject gets the space — up to +56% usable height in testing) plus a new **📖 Past homework page** (reverse-chronological, colour-coded, searchable, per-day delete); competition page **click-a-name toggles** the point (click a wrong name again to undo, no need to cancel the task first) and the point bar now scales with the big-screen factor (it was only 26 px on a 3480 display); changing a task value is now **non-retroactive** (already-lit students keep their original value, and the hint text finally says so); fixed the **duty roster being clipped by class posts** and **student names being truncated on class-post cards**; desensitisation now covers 5 newly added storage identifiers
- **v2.5.0** — Fixed a script-abort defect that silently disabled **many buttons at once** (files generated with 2.4.0 / 2.4.1 are affected — please regenerate); card-draw odds now follow a **rarity-only skewed long tail** independent of a student's point level, with a level-independent soft pity (9 SR-less draws in a row → the 10th guarantees SR+) and the real percentages shown on the page; the competition page gained a **round status badge** (not started / today +N · total / stale-score warning); the privilege bag now fits 12 cards per row and scrolls to the end; English UI completed for the card page (967 dictionary entries + 109 pattern rules); three new release gates for template drift, translation drift and desensitisation
- **v2.4.1** — Re-packaged: ships ready-to-run HTML files (blank class + web generator), no scripting required
- **v2.4.0** — Fixed 16 null-reference bugs; added the auto-refresh warning; seating spacing, one-tap duty points with frosted-glass animation, recitation spacing and other UI polish
- **v2.3.1** — English UI polish: nested translation in template rules (`第1节 · 数学` → `Period 1 · Math`), team names and other missing strings added, two engine defects fixed
- **v2.3.0** — **Chinese / English interface switching** (⚙ Settings, first item): the whole UI follows the selected language; student names, poems, rhymes, word data and editable team names are never translated
- **v2.2.0** — Easier onboarding: added a **web generator** (zero install) and a **ready-to-use file**; built-in **❓ Having trouble?** panel; fixed timetable-season switching resetting custom timetables, and un-recoverable file-write permission failures
- **v2.1.1** — Fixed generated files showing the default class name in the header
- **v2.1.0** — Fixed Markdown-table timetable import; card-draw buttons never bound; high-score crash
- **v2.0.0** — Animal avatar level system (12 watercolour pets, star-based levelling, unlimited Lv), 1.8× scaling for 3480 px classroom displays

## License

[MIT](LICENSE)

---

_Author: 粉笔与代码 ("Chalk and Code") — a small tool written by a teacher, for teachers._
