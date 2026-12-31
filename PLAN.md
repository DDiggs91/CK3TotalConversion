# CK3 Total Conversion Template: Plan of Work

This plan sets the goal, scope, decisions and order of work. It leaves detailed design to each phase.

## 1. Goal

Build a public template repo for total conversion mods for Crusader Kings III (CK3). It contains a small mod that loads and runs, with one plain, documented example of every supported feature.

- **Who it's for:** modders who have already made a small CK3 mod, and the AI agents working for them. They read it to learn which files a total conversion needs and how those files fit together.
- **What it isn't:** a game people play for fun. A thin, sparse game is the intended result.
- **What comes next:** the project owner will use the template to build a real mod.

There are three deliverables:

1. **The template mod.**
2. **The bridge:** a Windows helper that lets an agent in the dev container run CK3 and read the results, so nobody has to copy logs by hand.
3. **Docs, conventions and validation** that work for both people and agents.

## 2. Decisions already made

| Topic | Decision |
|---|---|
| Game version | CK3 1.21.2 on Steam. Support one version at a time. |
| DLC | Build and test with every DLC that adds systems installed. The template may depend on them, and running without them is not a goal. Cosmetic DLC must not be required. |
| Vanilla rules, UI and art | Keep, except for the large DLC systems (see below). |
| Vanilla content | Remove all of it, including generic content such as traits, doctrines, buildings, men-at-arms and events. Replace it with our own minimal examples. |
| Large DLC systems (travel and activities, epidemics, nomads, administrative government, landless adventurers, trade and similar; Phase 3 sets the full list) | Iteration 1: turn off or remove, and document how. Iteration 2: remake each as a small example. Exception: iteration 1 includes one example activity. |
| Map | One small, finished, invented continent. A map generator is not a deliverable. Scripts used to make the map are fine. |
| Style | Plain and unthemed ("Example Kingdom", "Example Faith"), so it is easy to search and replace. |
| Docs | Markdown in the repo, one page per feature, linked to its working example. |
| Publishing | Public GitHub repo, MIT licence for our own work. Steam Workshop is a later decision. |

**"Vanilla"** means the unmodified base game. **"Rules"** means the systems the game runs on: war, marriage, succession, council, schemes, stress, lifestyles, laws, combat and AI. **"Content"** means the individual items that fill those systems, such as a particular trait, scheme or event.

If the engine or UI needs a specific vanilla item to exist, keep the smallest possible stub and document why.

## 3. Scope of iteration 1

**One working example of each:**

- **World:** map, landed titles, title and province history, bookmark and start date
- **People:** characters, dynasties, traits, education
- **Society:** cultures, religions, a custom government
- **Realm:** buildings, men-at-arms, council positions
- **Gameplay:** events, decisions, formable titles, schemes, lifestyles, one activity

English text (localization) is needed for all of them. Supporting pieces, such as laws, reasons for war (casus belli) and character interactions, are included only as far as the rules need them to work.

**World size:** about 20–50 provinces, a few kingdoms, 2–3 cultures and 2 religions.

**Out of scope:** custom coats of arms, custom UI, 3D art and music. The game's existing art is used instead. If a feature such as a new council position cannot work without a UI change, make the smallest change needed and document it.

## 4. Working environment

- Agents work in a Linux dev container. The repo is stored on the Windows `C:` drive, so both sides see the same files.
- The container cannot start Windows programs. That is why the bridge is needed.
- These local reference folders are ignored by git and must never be committed:
  - `vanilla/`: copies of the 1.21.2 `game`, `clausewitz` and `jomini` folders. The owner supplies them. **`vanilla/game/` is the authority on correct syntax.** `ck3-tiger` needs the other two.
  - `ate/`: the After the End mod. Use it to see how a large conversion is structured. It targets 1.19, so check anything learned from it against `vanilla/`. Do not copy its files into the template.
- The mod should sit in its own subfolder, separate from docs and tools.

## 5. The bridge

**What it must do:** let an agent start the game with the mod, get it into a running game, run a test, collect the evidence and close it, with no human involved.

**Allowed commands, and nothing else:**

1. Launch the game with the template mod (or unmodified, for the baseline) and, when asked, continue into a running game
2. Stop the game
3. Fetch logs and crash reports
4. Take a screenshot of the game
5. Run a named test from the repo

**Safety rules:**

- It never runs general Windows commands. Command arguments, including test names, are checked strictly.
- The owner starting the helper is the permission to launch CK3. When the helper is off, nothing can run.
- The running copy of the helper is installed by the owner **outside the repo**, so an agent editing the repo cannot change what the helper is allowed to do.
- A test is CK3 script or a list of in-game console commands stored in the repo. It is never a Windows script, so it can only affect the game. Phase 2 settles the exact format.

**Setup:** a one-time step, run by the owner, registers the repo's mod folder with CK3 on Windows. The helper's installer can do this.

**Suggested design:** the helper watches a git-ignored folder in the repo for request files and writes results back there. This needs no network port. Change it if early testing shows a problem.

An agent does not need to play the game. Scripted input is only for getting from the main menu into a running game, if no launch option does that.

**What the game offers for this.** The bridge uses `-skip`, `-play` and `scripted_tests`, which work in 1.21.2. We haven't needed the others:

- `vanilla/game/_commandline_options.info` lists launch options to skip the menu and start as a chosen ruler (`-skip`, `-play`, `-bookmark`), run an automated test, save every few years and suppress the error log pop-up.
- `vanilla/game/tests/_tests.info` documents a pass/fail test format, run with the console command `scripted_tests`.

## 6. Phases

### Phase 1: Foundations
Set up the repo layout, licence, first conventions (naming, file organisation, IDs) and an agent guide (`CLAUDE.md`). Set up `ck3-tiger`, a community script checker, if it works with 1.21.2.

**Done when:** a new agent can find its way around, and the files for an empty mod are in place. Phase 2 proves that it loads.

### Phase 2: Bridge
Build and prove the bridge, first on the unmodified game and then on the empty mod. Record the errors the unmodified game logs by itself, as a baseline.

**Done when:** an agent can complete the full launch, test, collect and close cycle alone, including after a crash or a hang.

### Phase 3: Strip-down investigation
Use the bridge to find out what can be removed, what must stay as a stub, and how to turn off the large DLC systems. Desk research is in [docs/vanilla-removal.md](docs/vanilla-removal.md).

**Done when:** there is a tested list of what can and cannot be removed. This list is also a key part of the guide. Expect to update it in Phase 4, because some removals can only be confirmed once our own map and history replace vanilla's.

### Phase 4: Minimal world
Build the map, titles, history, characters, and the basic cultures and religions they depend on. Apply the strip-down.

**Done when:** the game loads our continent, and a ruler can be selected and played. This is the first playable version.

### Phase 5: Feature examples
Add the remaining features from section 3 one at a time. Each one needs a working example, a named test and a doc page before it counts as finished.

**Done when:** every item in section 3 has all three.

### Phase 6: Guide and final checks
Finish the guide: a getting-started page, the feature pages, the removal list, how to rename and replace the examples, and how to update after a game patch. Then have a fresh agent add something new using only the repo's docs, and fix whatever confuses it.

**Done when:** everything in section 7 passes.

### Iteration 2 (later): Large DLC systems
Remake each system as a small example, one at a time, using the same example, test and doc page standard. Candidates include travel and activities, epidemics, nomads, administrative government, landless adventurers and trade. Plan this once iteration 1 is finished.

## 7. When iteration 1 is finished

- The game loads with no errors caused by the mod. This includes errors in vanilla files caused by something we removed. Errors in the Phase 2 baseline don't count. If an error proves unavoidable, only the owner can accept it, and it must be documented.
- A player can pick a ruler from the bookmark and start playing.
- The game runs unattended for 50 in-game years without crashing.
- Every feature in section 3 has a working example, a passing test and a doc page.
- An agent can check all of this through the bridge, without a human reading or copying logs.
- The repo contains no After the End files. Vanilla files are copied in only when one must be edited to override it, and each case is documented.

## 8. Known risks

| Risk | Response |
|---|---|
| CK3's no-graphics mode has reportedly crashed on launch since 1.16. | Plan for a visible game window. Retest in Phase 2. |
| It is not yet known how to get into a running game, start a test, or run 50 years unattended. | Solve this first in Phase 2, because later phases depend on it. Section 5 lists promising leads. |
| Vanilla scripts and the engine refer to each other heavily, so removing all content may break things in unexpected ways. | Simulations show that clearing all content together breaks far less than removing one area at a time. Clear it, then add back stubs until the game loads without errors. |
| `ck3-tiger` has no release for 1.21. We build a pinned development version that covers 1.21.2. | Treat it as a helpful first check. The game's own logs decide. |
| A new game patch arrives mid-project. | Stay on 1.21.2 until iteration 1 is finished, then update on purpose. |

## 9. What the owner needs to do

- Copy the 1.21.2 `game`, `clausewitz` and `jomini` folders to `vanilla/`.
- Own the DLC that adds systems.
- Install the bridge helper on Windows, and start it when agents may run the game.
- Expect the game to take over the screen while tests run.
