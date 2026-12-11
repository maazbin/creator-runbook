# Local production studio

From the repository root, run `python skills/creator-runbook/scripts/dashboard.py --open`. An installed skill can run its own `scripts/dashboard.py` directly. The address defaults to `http://127.0.0.1:4177`. Use `--port` for another port and `--desk` for a specific production desk. Point the dashboard and `channels.py` at the same desk. The local dashboard requires Python 3.10+ and its standard library. Rendering a new video uses the dependencies in [production](production.md).

## Project layout

The dashboard's **New project** action creates the following folders in the private desk. Get the exact path from **Files**.

```text
~/.creator-runbook/
  channels.sqlite              project stages, job links and human feedback
  formats/<series>.json         recurring creator format, host, voice and references
  assets/<channel>/            approved inputs for channel jobs
  deliveries/<channel>/        outputs from the existing queue
  projects/<project>/
    brief/                     commission and consistency notes
    research/                  evidence, credits and permissions
    script/                    recording copy and shot plan
    production/                cover.jpg, master.mp4 and production media
    review/                    proof frames, checks and test notes
    release/<packet-id>/       platform.json, post.txt and upload assets
```

A creator can keep several projects and several accounts on one platform. Choose a distinct packet ID per account or variant. The sidebar switches projects. The current stage is a human or agent progress decision. Change it in **Pipeline**. Clicking a stage shows the files for that part of production. File counts include supported copy, documents, audio, video and still images. Use **Platforms** to open a packet, copy public text, inspect files, change a manually prepared packet's status, or leave a review. Marking a packet published records a local decision.

Use **Add platform** for hand-prepared work. Agents can write the same files in the project folder. A packet's `platform.json` takes `platform`, `kind`, `status` and an optional `title`. Use the human-readable labels shown in the form. Put public copy in `post.txt`, optional public title in `title.txt`, private test notes in `release.json` and uploadable files alongside them. When a finished queue job already has the packet, link the job and use its existing delivery folder. Refocusing the dashboard reloads disk changes.

## Delivering cuts to the dashboard

Keep the preferred master in `production/master.mp4`. Place other delivered edits in `production/cuts/` with meaningful names. Keep intermediate renders in the edit workspace. Each release folder gets its own actual upload attachment, title and public post. Give separate edits for the same platform distinct packet IDs. An untranslated release can stay on hold with its pending attachment identified.

Open `http://127.0.0.1:4177/?project=PROJECT_ID&packet=PACKET_ID#Platforms` using the running server's port. Select each destination and check its player or image, text, additional replies and tags. Compare the runtime and language with the commissioned cut. Project cuts lists the master and delivered video variants. When working with Runbook Studio, save the project ID as `creator_project` in its local `business.json`; set `creator_port` only for a custom port. When Brand Runbook supplies a creative brief, carry its approved presenter and editorial preferences into the private series format.

## Human feedback in the next assignment

In **Feedback**, choose **Went well**, **Improve** or **Next experiment**, choose a destination or the whole project, and record the specific observation. Distinguish a viewer's reaction from measured audience results. New and reclaimed assignments receive the latest 20 project notes, including their destination and timestamp. Use relevant feedback while retaining the current brief and evidence.

```sh
python skills/creator-runbook/scripts/channels.py claim studio-linkedin next-post --project making-yarmuk
```

Use an already configured channel and a real project ID from Files. The claim returns the project directory. Earlier jobs remain visible under **Pipeline → Production queue** and can be linked explicitly. A ready queue job keeps its original status and files. The dashboard listens on the loopback interface of the machine that runs it. Only the skill code, public examples and README screenshots belong in the public repository.
