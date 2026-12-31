"use strict";
const $ = (s) => document.querySelector(s),
  home = $("#main"),
  dlg = $("#dlg");
const pages = ["Overview", "Pipeline", "Platforms", "Feedback", "Files", "Content library"];
const paths = [
  "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  "M4 6h16 M4 12h12 M4 18h8 M4 4v4 M16 10v4 M12 16v4",
  "M12 3l9 5-9 5-9-5z M3 12l9 5 9-5 M3 16l9 5 9-5",
  "M4 4h16v12H9l-5 4z M8 8h8 M8 12h5",
  "M3 6h7l2 2h9v12H3z",
  "M3 4h18v16H3z M3 10h18 M9 4v16",
];
const icon = (i) =>
  '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' +
  paths[i] +
  '"/></svg>';
const esc = (t) =>
  String(t ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const btn = (action, label, style = "outline", value = "") =>
  '<button class="' +
  style +
  '" data-act="' +
  action +
  '" data-val="' +
  esc(value) +
  '">' +
  label +
  "</button>";
const status = (s) =>
  '<span class="tag ' +
  esc(
    String(s)
      .toLowerCase()
      .replace(/[^a-z]/g, ""),
  ) +
  '">' +
  esc(s) +
  "</span>";
const selects = (values, chosen) =>
  values
    .map(
      (v) =>
        "<option " +
        (v === chosen ? "selected" : "") +
        ">" +
        esc(v) +
        "</option>",
    )
    .join("");
const section = (name, control = "") =>
  '<div class="sectionhead"><h2>' + esc(name) + "</h2>" + control + "</div>";
const card = (c) => '<section class="panel pad">' + c + "</section>";
const kinds = ["Text", "Video", "Carousel", "Image", "Document"];
const colors = {
  Text: "#8673d2",
  Video: "#e48c65",
  Carousel: "#5c9f91",
  Image: "#dbb154",
  Document: "#749bc2",
};
const badges = {
  youtube: "▶",
  instagram: "◎",
  linkedin: "in",
  tiktok: "♪",
  x: "𝕏",
  bilibili: "▣",
};
let state,
  view = pages.includes(decodeURIComponent(location.hash.slice(1)))
    ? decodeURIComponent(location.hash.slice(1))
    : "Overview";
let current = new URL(location.href).searchParams.get("project") || "",
  packetId = new URL(location.href).searchParams.get("packet") || "",
  filter = "",
  stageView = "",
  timer,
  loadSeq = 0;
function flash(t) {
  const el = $("#toast");
  el.textContent = t;
  el.style.display = "block";
  clearTimeout(timer);
  timer = setTimeout(() => (el.style.display = "none"), 2400);
}
async function load(onlyIfChanged = false) {
  const seq = ++loadSeq;
  const response = await fetch(
    "/api/state" + (current ? "?project=" + encodeURIComponent(current) : ""),
  );
  if (!response.ok) {
    if (current && response.status === 400) {
      current = "";
      return load();
    }
    throw Error("The local studio could not load.");
  }
  const data = await response.json();
  if (seq !== loadSeq) return;
  if (onlyIfChanged && JSON.stringify(state) === JSON.stringify(data)) return;
  state = data;
  current = state.project?.id || "";
  render();
}
function nav(p) {
  view = p;
  filter = "";
  stageView = "";
  document.body.classList.remove("menu");
  render();
  home.focus();
}
function render() {
  const p = state.project;
  const visiblePackets = (p?.packets || []).filter(x => !filter || x.kind === filter);
  const selected = visiblePackets.find(x => x.id === packetId) ||
    visiblePackets.find(x => x.platform.toLowerCase() === "youtube") || visiblePackets[0];
  const url = new URL(location.href);
  url.hash = view;
  if ((view === "Platforms" || view === "Overview") && selected) {
    packetId = selected.id;
    url.searchParams.set("packet", packetId);
  } else url.searchParams.delete("packet");
  current
    ? url.searchParams.set("project", current)
    : url.searchParams.delete("project");
  history.replaceState(null, "", url);
  $("#nav").innerHTML = pages
    .map(
      (n, i) =>
        '<button data-act="nav" data-val="' +
        n +
        '" class="navbtn ' +
        (n === view ? "sel" : "") +
        '" ' +
        (n === view ? 'aria-current="page"' : "") +
        ">" +
        icon(i) +
        n +
        "</button>",
    )
    .join("");
  $("#projects").innerHTML = state.projects
    .map(
      (r) =>
        '<button class="project ' +
        (r.id === current ? "sel" : "") +
        '" data-act="project" data-val="' +
        esc(r.id) +
        '"><i></i>' +
        esc(r.title) +
        "</button>",
    )
    .join("");
  $("#crumb").textContent = view;
  const heading =
    '<div class="heading"><h1>' +
    {
      "Content library": "Content library",
      Overview: "Studio overview",
      Pipeline: "Production pipeline",
      Platforms: "Platform releases",
      Feedback: "Review feedback",
      Files: "Project files",
    }[view] +
    "</h1>" +
    (p && view === "Feedback"
      ? btn("review", "+ Add feedback", "primary")
      : p && view === "Platforms"
        ? btn("packet", "+ Add platform", "primary")
        : "") +
    "</div>";
  if (!p) {
    home.innerHTML =
      heading +
      card(
        '<h2>Create your first project</h2><p class="muted info">A project brings your brief, production files, platform packets and reviewer notes together on this machine.</p>' +
          btn("new", "Create project", "primary"),
      ) +
      (view === "Pipeline" ? queue() : "");
    return;
  }
  if (view === "Content library") {
    home.innerHTML = heading + '<div id="library" aria-busy="true">Loading projects…</div>';
    showLibrary($("#library"));
    return;
  }
  if (view === "Overview")
    home.innerHTML =
      heading +
      hero(p) +
      compareOverview(p, selected) +
      section(
        "Production pipeline",
        btn("nav", "View pipeline →", "textbtn", "Pipeline"),
      ) +
      steps(p) +
      section(
        "Platform releases",
        btn("nav", "View all →", "textbtn", "Platforms"),
      ) +
      packets(p) +
      section("Review feedback", btn("review", "+ Add feedback", "soft")) +
      notes(p.reviews.slice(0, 2));
  if (view === "Pipeline")
    home.innerHTML =
      heading +
      steps(p) +
      section(
        stageView || p.stage,
        btn("stage", "Change current stage", "outline"),
      ) +
      card(fileList(p.tree[stageView || p.stage])) +
      section("Production queue") +
      queue();
  if (view === "Platforms") {
    const options = [...new Set(p.packets.map((v) => v.kind))];
    const plan = p.coverage;
    const progress = !plan ? "" : plan.error
      ? '<p role="alert">Check destinations.json · ' + esc(plan.error) + '</p>'
      : '<p class="muted" role="status"><strong>' + plan.drafted + ' of ' + plan.total +
        '</strong> planned drafts with copy' +
        (plan.missing.length ? ' · Missing copy or on hold · ' + esc(plan.missing.join(", ")) :
          ' · Check the attachments and play each cut before posting.') + '</p>';
    home.innerHTML =
      heading + progress +
      '<div class="flex"><span class="muted">' +
      esc(p.title) +
      '</span><select id="filter" class="filter" aria-label="Filter by format"><option value="">All formats</option>' +
      selects(options, filter) +
      '</select></div><div style="margin-top:16px">' +
      visiblePackets.map(x => '<button class="release-choice" data-act="openpacket" data-val="' +
        p.packets.indexOf(x) + '" aria-pressed="' + (x === selected) + '">' +
        esc(x.platform) + (p.packets.filter(k => k.platform === x.platform).length > 1 ? ' · ' + esc(x.title || x.id) : '') +
        '</button>').join("") + "</div>" +
      (selected ? releasePreview(selected, p.packets.indexOf(selected)) : card("No releases in this view.")) +
      projectCuts(p);
  }
  if (view === "Feedback")
    home.innerHTML =
      heading +
      '<div class="flex"><span class="muted">' +
      esc(p.title) +
      '</span><select id="filter" class="filter" aria-label="Filter feedback"><option value="">All feedback</option>' +
      selects(["Went well", "Improve", "Next experiment"], filter) +
      '</select></div><div style="margin-top:16px">' +
      notes(p.reviews.filter((x) => !filter || x.kind === filter)) +
      "</div>";
  if (view === "Files")
    home.innerHTML =
      heading +
      card(
        '<div class="eyebrow">Local project directory</div><div class="path info">' +
          esc(p.directory) +
          "</div>" +
          state.stages
            .map(
              (s, i) =>
                "<details " +
                (i === 0 ? "open" : "") +
                "><summary>" +
                esc(
                  [
                    "brief",
                    "research",
                    "script",
                    "production",
                    "review",
                    "release",
                  ][i],
                ) +
                '/ <span class="muted"> · ' +
                p.tree[s].length +
                " files</span></summary>" +
                fileList(p.tree[s]) +
                "</details>",
            )
            .join(""),
      );
}
function hero(p) {
  const totals = {};
  for (const v of p.packets) totals[v.kind] = (totals[v.kind] || 0) + 1;
  const sets = Object.entries(totals).sort((a, b) => b[1] - a[1]);
  let stop = 0;
  const slices = sets
    .map(([k, n]) => {
      const from = stop;
      stop += (100 * n) / p.packets.length;
      return (colors[k] || "#999") + " " + from + "% " + stop + "%";
    })
    .join(",");
  return (
    '<div class="hero-grid"><section class="hero">' +
    (p.cover ? '<img alt="" src="' + esc(p.cover) + '">' : "") +
    '<div><div class="eyebrow">Current project</div><h2>' +
    esc(p.title) +
    "</h2><p>" +
    esc(p.summary) +
    "</p>" +
    (p.preview
      ? btn("play", "▶ &nbsp;Watch cut", "white")
      : btn("nav", "Open project files", "white", "Files")) +
    '</div></section><section class="card mix"><h3>Release mix</h3><div class="mixbody"><div class="donut" style="background:' +
    (sets.length ? "conic-gradient(" + slices + ")" : "#e8e6ef") +
    '"><div>' +
    p.packets.length +
    '<small>packets</small></div></div><div class="legend">' +
    (sets
      .map(
        ([k, n]) =>
          '<div><i style="background:' +
          (colors[k] || "#999") +
          '"></i>' +
          esc(k) +
          "<b>" +
          n +
          "</b></div>",
      )
      .join("") || '<span class="muted">No releases yet</span>') +
    "</div></div></section></div>"
  );
}
function steps(p) {
  const active = state.stages.indexOf(p.stage);
  return (
    '<div class="panel pipeline">' +
    state.stages
      .map(
        (s, i) =>
          '<button class="step ' +
          (i < active ? "done" : i === active ? "active" : "") +
          '" data-act="step" data-val="' +
          s +
          '" aria-label="' +
          s +
          ", " +
          (i === active ? "current stage, " : "") +
          p.tree[s].length +
          ' files"><i>' +
          (i < active ? "✓" : i + 1) +
          "</i><strong>" +
          s +
          "</strong><small>" +
          (i === active
            ? "Current stage"
            : p.tree[s].length +
              (p.tree[s].length === 1 ? " file" : " files")) +
          "</small></button>",
      )
      .join("") +
    "</div>"
  );
}
function packets(p, f = "") {
  const list = p.packets.filter((x) => !f || x.kind === f);
  return list.length
    ? '<div class="platforms">' +
        list
          .map((v, i) => {
            const key = v.platform.toLowerCase(),
              badge = badges[key] || v.platform[0];
            return (
              '<button class="card packet" data-act="openpacket" data-val="' +
              p.packets.indexOf(v) +
              '"><div class="packtop"><span class="badge ' +
              esc(key.replace(/[^a-z]/g, "")) +
              '">' +
              esc(badge) +
              "</span><h3>" +
              esc(v.platform) +
              '</h3></div><div class="packbottom"><span>' +
              esc(v.kind) +
              "</span>" +
              status(v.status) +
              "</div></button>"
            );
          })
          .join("") +
        "</div>"
    : card('<p class="muted">No platform packets in this view.</p>');
}
function packetPreview(packet) {
  const videos = packet.files.filter((f) => /\.(mp4|webm)$/i.test(f.name));
  if (videos.length) return videos.map((f) => '<figure class="assetpreview"><video controls playsinline preload="metadata" aria-label="' + esc(f.name) + '" src="' + esc(f.url) + '"></video>' + (videos.length > 1 ? '<figcaption>' + esc(f.name) + '</figcaption>' : '') + '</figure>').join("");
  if (!["Image", "Carousel"].includes(packet.kind)) return "";
  return '<div class="imageproofs">' + packet.files.filter((f) => /\.(jpg|jpeg|png|webp)$/i.test(f.name)).map((f) => '<a href="' + esc(f.url) + '" target="_blank" rel="noopener"><img src="' + esc(f.url) + '" alt="' + esc(f.name) + '" loading="lazy"></a>').join("") + '</div>';
}
function reviewLink(label, url) {
  try {
    const u = new URL(url);
    if (u.protocol === "https:" && !u.username && !u.password)
      return '<a target="_blank" rel="noopener noreferrer" href="' + esc(u.href) + '">' + esc(label) + '</a>';
  } catch {}
  return "";
}
function postingNotes(info) {
  const {policy, surface, variants, ...other} = info;
  const extra = Object.entries(other).map(([key,val]) =>
    '<p><strong>' + esc(key.replace(/_/g," ")) + '</strong> ' + esc(val) + '</p>').join("");
  if (!policy || typeof policy !== "object") return extra;
  const fields = [["Disclosure", policy.disclosure], ["Rights", policy.rights],
    ["Mentions", policy.credit || "Profile review needed"],
    ["Tags", policy.tag_reason || "Tag review needed"], ["Discovery", policy.discovery]];
  const sources = [reviewLink("Platform guidance", policy.source),
    ...Object.entries(policy.mentions || {}).map(([name,url]) => reviewLink(name, url))];
  return '<details class="posting-notes"><summary>Before posting' +
    (policy.clearance === "pending" ? '<span>Rights pending</span>' : '') +
    '</summary><small>Private · ' + esc(surface || "Release") + ' · ' + esc(policy.checked) +
    '</small><dl>' + fields.filter(([,text]) => text).map(([label,text]) =>
      '<dt>' + label + '</dt><dd>' + esc(text) + '</dd>').join("") +
    '</dl>' + extra + '<div class="flex">' + sources.filter(Boolean).join("") + '</div></details>';
}
function variantCopy(packet, key) {
  const pair = packet.release.variants;
  const text = pair[key].text.trim();
  if (pair.field === "title") return text;
  return packet.post.trim().replace(/^[^\r\n]*/, () => text);
}
function compareOverview(project, packet) {
  if (!packet) return "";
  const packets = project.packets;
  const count = packets.filter(x => x.release.variants?.A && x.release.variants?.B).length;
  const index = packets.indexOf(packet);
  const tabs = packets.map((x,i) => {
    const label = x.platform + (packets.some(y => y !== x && y.platform === x.platform) ? " · " + x.id : "");
    const lead = x.release.variants?.lead;
    return '<button class="release-choice" data-act="compare" data-val="' + i +
      '" aria-pressed="' + (i === index) + '">' + esc(label) +
      (lead ? '<b>' + esc(lead) + '</b>' : '') + '</button>';
  }).join("");
  return section("A/B choices", btn("openpacket","Open release →","textbtn",index)) +
    '<section class="panel ab-overview"><div class="ab-tabs" aria-label="Compare by platform">' +
    tabs + '</div>' + variantPanel(packet, index) +
    '<div class="ab-footer"><span>' + count + ' of ' + packets.length + ' releases with options</span>' +
    (packet.release.policy?.clearance === "pending" ? '<strong>Rights pending</strong>' : '') +
    '<span>Changes stay in this local release.</span></div></section>';
}
function variantPanel(packet, index) {
  const pair = packet.release.variants;
  if (!pair) return '<div class="ab-empty"><span>No A/B choices yet for ' + esc(packet.platform) +
    '.</span>' + btn("abbrief","Copy brief for agent","soft",index) + '</div>';
  if (!["A","B"].every(key => typeof pair[key]?.text === "string" && pair[key].text.trim()))
    return '<p class="muted">A/B options incomplete. Check release.json.</p>';
  const title = pair.field === "title";
  const mode = pair.compare ?? (packet.kind === "Video" ? "package" : "copy");
  const copyName = title ? "Title" : "Opening line";
  const label = mode === "cover" ? "Cover only" : mode === "copy" ? copyName + " only" :
    copyName + " and cover together";
  const plan = pair.plan;
  const comparison = plan ? '<details class="posting-notes"><summary>How to compare</summary>' +
    ["hypothesis","metric","denominator","window","decision"].map(k =>
      '<p><strong>' + k[0].toUpperCase() + k.slice(1) + '</strong> ' +
      esc(plan[k] || "Missing") + '</p>').join("") + '</details>' : "";
  const editable = state.canSelectVariants && !packet.channel && packet.status !== "Published";
  const cards = ["A","B"].map(key => {
    const v = pair[key];
    const img = packet.files.find(f => f.relative === v.image && /\.(png|jpe?g|webp)$/i.test(f.name));
    const src = img ? esc(img.url) : "";
    const frame = Number.isFinite(v.frame) ? btn("abframe","Frame " + v.frame + "s","outline",index+"-"+key) : "";
    const active = pair.lead === key;
    return '<article class="ab-option' + (active ? ' ab-active' : '') + '"><div class="ab-label">' + key +
      (active ? '<span>Local choice</span>' : '') + '</div>' +
      (src ? '<a class="ab-image" href="' + src + '" target="_blank" rel="noopener"><img src="' +
        src + '" alt="' + esc(v.alt || key + " cover") + '"></a>' : '') +
      '<p>' + esc(v.text) + '</p><div class="ab-tools">' +
      (editable && !active ? btn("abselect","Use " + key,"primary",index+"-"+key) : "") +
      btn("abcopy", (title ? "Copy title " : "Copy post ") + key,"soft",index+"-"+key) +
      (src ? '<a href="' + src + '" download="' + esc(img.name) + '">Save cover ' + key + '</a>' : '') +
      frame + '</div></article>';
  }).join("");
  return '<section class="ab-panel"><h3>' + label +
    ' · ' + esc(packet.platform) + '</h3><div class="ab-options">' + cards +
    '</div><p class="muted"><strong>Suggested ' + esc(pair.suggested || pair.lead) + '</strong> · ' +
    esc(pair.note) + '</p>' + comparison +
    '<p class="muted">Selecting a draft here leaves the platform unchanged. Verify uploads and tests separately.</p>' +
    (editable ? '' : '<small>Read only · ' +
      (!state.canSelectVariants ? 'Restart Studio to enable saving' :
        packet.channel ? 'Linked delivery' : 'Published') + '</small>') + '</section>';
}
function releasePreview(x, index) {
  const preview = packetPreview(x);
  const post = x.post.trim();
  const lead = post.split(/\r?\n/)[0];
  const publicText = lead.length <= 140 && lead !== post
    ? '<b>' + esc(lead) + '</b>' + esc(post.slice(lead.length)) : esc(post);
  const extras = x.files.filter(f => /\.txt$/i.test(f.name) && !["post.txt","title.txt"].includes(f.name.toLowerCase()) && !(x.tags && f.name === "Tags.txt"));
  return '<section class="panel release-review"><div class="release-media">' +
    (preview || (x.kind === "Video" ? '<p class="muted">Video attachment pending.</p>' : '')) +
    '</div><div class="release-copy"><div class="flex"><strong>' + esc(x.platform + " · " + x.kind) +
    '</strong>' + status(x.status) + '</div>' +
    (x.title ? '<div class="flex post-title"><h2>' + esc(x.title) + '</h2>' +
      btn("copytitle","Copy title","outline",index) + '</div>' : '') +
    (x.post ? '<div class="flex"><h3>Post copy</h3>' + btn("copy","Copy post","outline",index) +
      '</div><div class="copy public-copy">' + publicText + '</div>' : '<p class="muted">Post copy pending.</p>') +
    (x.tags ? '<div class="flex"><h3>Tags</h3>' + btn("copytags","Copy tags","outline",index) +
      '</div><div class="copy tags">' + esc(x.tags) + '</div>' : '') +
    extras.map(f => '<details class="copyfile" data-file="' + esc(f.url) + '"><summary>' +
      esc(f.name.replace(/\.txt$/i,"")) + '</summary><div class="copy" aria-live="polite"></div></details>').join("") +
    variantPanel(x, index) + postingNotes(x.release) +
    '<details><summary>Release files</summary>' + fileList(x.files) + '</details>' +
    btn("review","Add feedback","soft",x.channel || x.platform) +
    (x.channel ? "" : " " + btn("editstatus","Change status","outline",index)) + '</div></section>';
}
function projectCuts(p) {
  const cuts = p.tree.Production.filter(f => /\.(mp4|webm)$/i.test(f.name));
  return cuts.length ? '<details class="panel cut-list"><summary>Project cuts (' + cuts.length +
    ')</summary>' + cuts.map(f => '<p><a href="' + esc(f.url) + '" target="_blank" rel="noopener">' +
    esc(f.url === p.preview ? "Project master" : f.relative) + '</a></p>').join("") + '</details>' : "";
}
document.addEventListener("toggle", async e => {
  const el = e.target;
  if (!el.matches?.("details.copyfile[open]") || el.dataset.loaded) return;
  const body = el.querySelector(".copy");
  try {
    const res = await fetch(el.dataset.file);
    if (!res.ok) throw Error();
    body.textContent = await res.text();
    el.dataset.loaded = "true";
  } catch { body.textContent = "Could not read this file. Open Release files to retry."; }
}, true);
async function showLibrary(target) {
  try {
    const projects = await Promise.all(state.projects.map(async ({id}) => {
      if (id === state.project.id) return state.project;
      const result = await fetch("/api/state?project=" + encodeURIComponent(id));
      if (!result.ok) throw Error("Could not load the project library.");
      return (await result.json()).project;
    }));
    if (!target.isConnected) return;
    const platforms = [...new Set(["YouTube","TikTok","Instagram","Facebook","Bilibili","X","LinkedIn", ...projects.flatMap(p => p.packets.map(k => k.platform))])];
    const rows = projects.map(p => {
      const project = '<button class="libproject" data-act="project" data-val="' + esc(p.id) + '">' + (p.cover ? '<img src="' + esc(p.cover) + '" alt="">' : '') + '<strong>' + esc(p.title) + '</strong></button>';
      const cells = platforms.map(platform => {
        const packets = p.packets.filter(k => k.platform === platform);
        return '<td data-platform="' + esc(platform) + '">' + (packets.length ? packets.map(k => '<button class="libpacket" data-act="librarypacket" data-project="' + esc(p.id) + '" data-val="' + esc(k.id) + '" aria-label="' + esc([p.title, platform, k.kind, k.status].join(", ")) + '"><strong>' + esc(k.kind) + '</strong><small>' + esc(k.status) + '</small></button>').join("") : '<span class="missing" aria-label="No platform content">—</span>') + '</td>';
      }).join("");
      return '<tr><th scope="row">' + project + '</th>' + cells + '</tr>';
    }).join("");
    target.innerHTML = '<p class="muted">Choose a platform entry to preview its content and copy.</p><div class="libscroll"><table class="libtable"><thead><tr><th scope="col">Project</th>' + platforms.map(p => '<th scope="col">' + esc(p) + '</th>').join("") + '</tr></thead><tbody>' + rows + '</tbody></table></div>';
  } catch (e) {
    target.textContent = e.message;
  } finally {
    target.removeAttribute("aria-busy");
  }
}
function fileList(list) {
  return list.length
    ? list
        .map(
          (f) =>
            '<div class="row"><a class="file" href="' +
            esc(f.url) +
            '" target="_blank" rel="noopener">' +
            esc(f.relative) +
            '</a><span class="muted tiny">' +
            (f.bytes > 1048576
              ? (f.bytes / 1048576).toFixed(1) + " MB"
              : Math.ceil(f.bytes / 1024) + " KB") +
            "</span></div>",
        )
        .join("")
    : '<p class="muted">No files here yet.</p>';
}
function queue() {
  const list = state.jobs.filter((j) => !j.project || j.project === current);
  return card(
    list.length
      ? list
          .map(
            (j) =>
              '<div class="row"><div><strong>' +
              esc(j.title || j.request_id) +
              '</strong><div class="muted">' +
              esc(j.channel) +
              " · " +
              esc(j.status) +
              (j.issue ? " · " + esc(j.issue) : "") +
              "</div></div>" +
              (!j.project && current
                ? btn("link", "Link to project", "outline", j.id)
                : "") +
              "</div>",
          )
          .join("")
      : '<p class="muted">No channel jobs linked or waiting to be linked.</p>',
  );
}
function notes(list) {
  return card(
    list.length
      ? list
          .map(
            (n) =>
              '<article class="note">' +
              status(n.kind) +
              "<p>" +
              esc(n.note) +
              "</p><small>" +
              esc(n.destination || "Whole project") +
              " · " +
              esc(
                new Date(n.created).toLocaleString(undefined, {
                  dateStyle: "medium",
                  timeStyle: "short",
                }),
              ) +
              "</small></article>",
          )
          .join("")
      : '<p class="muted">No feedback here yet. Record what worked or what to change in the next cut.</p>',
  );
}
function modal(title, body) {
  $("#modal").innerHTML =
    '<div class="dialoghead"><h2>' +
    esc(title) +
    '</h2><button aria-label="Close dialog" data-act="close">×</button></div>' +
    body;
  dlg.setAttribute("aria-label", title);
  if (!dlg.open) dlg.showModal();
}
function form(action, fields, submit) {
  return (
    '<form class="form" data-form="' +
    action +
    '">' +
    fields +
    '<div class="error" role="alert"></div><button class="primary" type="submit">' +
    submit +
    "</button></form>"
  );
}
const input = (label, name, type = "input", limit = 140, required = true) =>
  "<label>" +
  label +
  (type === "textarea" ? '<textarea rows="4"' : "<input") +
  ' name="' +
  name +
  '" maxlength="' +
  limit +
  '" ' +
  (required ? "required" : "") +
  ">" +
  (type === "textarea" ? "</textarea>" : "") +
  "</label>";
const choice = (label, name, values, chosen) =>
  "<label>" +
  label +
  '<select name="' +
  name +
  '">' +
  selects(values, chosen) +
  "</select></label>";
async function post(path, data) {
  const res = await fetch("/api/" + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  const result = await res.json();
  if (!res.ok) throw Error(result.error || "Could not save.");
  return result;
}
document.addEventListener("click", async (e) => {
  const b = e.target.closest("[data-act]");
  if (!b) return;
  const a = b.dataset.act,
    v = b.dataset.val,
    p = state?.project;
  try {
    if (a === "nav") return nav(v);
    if (a === "librarypacket") {
      const target = b.dataset.project;
      current = target;
      packetId = v;
      view = "Platforms";
      filter = "";
      await load();
      return;
    }
    if (a === "project") {
      if (view === "Content library") view = "Overview";
      current = v;
      packetId = "";
      stageView = "";
      filter = "";
      document.body.classList.remove("menu");
      return await load();
    }
    if (a === "close") {
      dlg.close();
      return;
    }
    if (a === "new")
      modal(
        "New project",
        form(
          "projects",
          input("Project name", "title") +
            input("Short brief", "summary", "textarea", 1100, false),
          "Create project",
        ),
      );
    if (a === "step") {
      view = "Pipeline";
      stageView = v;
      render();
      return;
    }
    if (a === "stage")
      modal(
        "Current pipeline stage",
        form(
          "stage",
          choice("Stage", "stage", state.stages, p.stage),
          "Save stage",
        ),
      );
    if (a === "review")
      modal(
        "Add review feedback",
        form(
          "feedback",
          choice("Feedback type", "kind", [
            "Went well",
            "Improve",
            "Next experiment",
          ]) +
            choice(
              "Applies to",
              "destination",
              [
                "Whole project",
                ...new Set(p.packets.map((r) => r.channel || r.platform)),
              ],
              v || "Whole project",
            ) +
            input("Observation", "note", "textarea", 2400),
          "Save feedback",
        ),
      );
    if (a === "packet")
      modal(
        "Add platform packet",
        form(
          "packet",
          input("Platform name", "platform", "input", 100) +
            input(
              "Packet ID (optional for multiple accounts)",
              "id",
              "input",
              63,
              false,
            ) +
            choice("Format", "kind", kinds) +
            choice("Status", "status", [
              "Draft",
              "In review",
              "Ready",
              "On hold",
              "Published",
            ]) +
            input("Public title (optional)", "title", "input", 200, false) +
            input("Post copy", "post", "textarea", 30000, false),
          "Create packet",
        ),
      );
    if (a === "play")
      modal(
        p.title,
        '<video controls autoplay playsinline src="' +
          esc(p.preview) +
          '"></video>',
      );
    if (a === "compare") {
      packetId = p.packets[Number(v)].id;
      render();
      home.querySelector('.ab-tabs [aria-pressed="true"]')?.focus({preventScroll:true});
      return;
    }
    if (a === "openpacket") {
      packetId = p.packets[Number(v)].id;
      view = "Platforms";
      render();
      home.querySelector('.release-choice[aria-pressed="true"]')?.focus({preventScroll:true});
      return;
    }
    if (a === "editstatus") {
      const x = p.packets[Number(v)];
      modal(
        "Update " + x.platform + " status",
        form(
          "status",
          '<input type="hidden" name="id" value="' +
            esc(x.id) +
            '">' +
            choice(
              "Packet status",
              "status",
              ["Draft", "In review", "Ready", "On hold", "Published"],
              x.status,
            ),
          "Save status",
        ),
      );
    }
    if (a === "abbrief") {
      const packet = p.packets[Number(v)];
      await navigator.clipboard.writeText("Use Creator Runbook for project " + p.id +
        ", packet " + packet.id + " (" + packet.platform + "). " +
        (packet.channel || packet.status === "Published" ? "Prepare a separate draft. " : "") +
        "Follow references/cover-tests.md. Preserve the approved media and credits. " +
        "Research the platform and topic, then prepare two distinct " +
        (packet.kind === "Video" ? "covers with frame times and " : "") +
        (packet.title ? "titles" : "opening lines") + ". Save both in Studio, explain the suggested lead, " +
        "set variants.compare and include a private variants.plan with hypothesis, metric, denominator, " +
        "window and decision rule. Verify both previews and check the packet. Keep it private.");
      return flash("Brief copied for your coding agent");
    }
    if (a === "abselect") {
      const [idx, key] = v.split("-");
      const packet = p.packets[Number(idx)];
      b.disabled = true;
      try {
        await post("variant", {project:p.id, id:packet.id, choice:key, expected:packet.release.variants});
        await load();
        flash(packet.platform + " · " + key + " selected locally");
      } finally {
        b.disabled = false;
      }
      return;
    }
    if (a === "abcopy" || a === "abframe") {
      const [idx, key] = v.split("-");
      const packet = p.packets[Number(idx)];
      if (a === "abcopy") {
        await navigator.clipboard.writeText(variantCopy(packet, key));
        flash((packet.release.variants.field === "title" ? "Title " : "Post ") + key + " copied");
      } else {
        if (view === "Overview") {
          const video = packet.files.find(f => /\.(mp4|webm)$/i.test(f.name));
          if (!video) return flash("Video unavailable");
          modal(packet.platform + " · Frame " + key,
            '<video controls playsinline preload="auto" src="' + esc(video.url) + '"></video>');
          dlg.querySelector("video").currentTime = packet.release.variants[key].frame;
          return;
        }
        const player = home.querySelector(".release-review video");
        if (!player) return flash("Video unavailable");
        player.pause();
        player.currentTime = packet.release.variants[key].frame;
        player.scrollIntoView({block:"center"});
      }
      return;
    }
    if (["copy","copytags","copytitle"].includes(a)) {
      const packet = p.packets[Number(v)];
      const field = {copy:"post",copytags:"tags",copytitle:"title"}[a];
      await navigator.clipboard.writeText(packet[field].trim());
      flash({post:"Post copied",tags:"Tags copied",title:"Title copied"}[field]);
    }
    if (a === "link") {
      await post("link", { project: current, job: Number(v) });
      await load();
      flash("Queue job linked");
    }
  } catch (err) {
    flash(err.message);
  }
});
document.addEventListener("submit", async (e) => {
  if (!e.target.dataset.form) return;
  e.preventDefault();
  const f = e.target;
  const action = f.dataset.form;
  const data = Object.fromEntries(new FormData(f));
  if (action !== "projects") data.project = current;
  const b = f.querySelector("[type=submit]");
  b.disabled = true;
  try {
    const r = await post(action, data);
    current = r.project;
    if (action === "projects") view = "Overview";
    if (action === "stage") stageView = data.stage;
    if (action === "packet") filter = "";
    dlg.close();
    await load();
    flash(action === "feedback" ? "Feedback saved" : "Saved to workspace");
  } catch (err) {
    f.querySelector(".error").textContent = err.message;
  } finally {
    b.disabled = false;
  }
});
home.addEventListener("load", ({target}) => {
  if (target.matches(".ab-overview .ab-image img"))
    target.classList.toggle("landscape", target.naturalWidth >= target.naturalHeight);
}, true);
document.addEventListener("change", (e) => {
  if (e.target.id === "filter") {
    filter = e.target.value;
    render();
  }
});
dlg.addEventListener("close", () => {
  if (!dlg.open) $("#modal").replaceChildren();
});
$("#mobile").onclick = () => document.body.classList.toggle("menu");
window.addEventListener("focus", () => {
  if (state && !dlg.open) load(true).catch((err) => flash(err.message));
});
load().catch((err) => {
  home.textContent = err.message;
});
