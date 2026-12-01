/* Everything v5: the collection, and the Headliner cover for each folder that the design page draws.
   V5.ROWS lists all 11 Home rows and 135 folders; tiles[] are the folders drawn here, the rest are named in more[]. */
(function () {
  const S = (k, name, ac, o = {}) => ({ t: "scene", k, name, ac, ...o });
  const B = (k, logo, ac, o = {}) => ({ t: "brand", k, logo, ac, ...o });
  const C = (logo, c1, c2, where, o = {}) => ({ t: "chart", logo, c1, c2, where, ...o });
  const P = (k, name, ac, o = {}) => ({ t: "person", k, name, ac, ...o });

  const ROWS = [
    { id: "top10", title: "Top 10 Today", mode: "Grid, All tab", kind: "Chart",
      rails: ["Top 10 movies", "Top 10 series"],
      tiles: [
        C("netflix", "#d4101b", "#0b6b2a", "Kenya", { ke: true, name: "Kenya" }),
        C("netflix", "#e50914", "#3a0006", "US", { name: "Netflix" }),
        C("prime-video", "#1a98ff", "#03204a", "US", { white: 1, name: "Prime Video" }),
        C("disney-plus", "#3a5cff", "#0a1a5c", "US", { name: "Disney+" }),
        C("hbo-max", "#9b3bff", "#2a0660", "US", { name: "HBO Max" }),
        C("apple-tv", "#9a9aaa", "#1c1c22", "US", { name: "Apple TV" }),
        C("paramount-plus", "#0a64ff", "#001a4d", "US", { white: 1, name: "Paramount+" }),
        C("crunchyroll", "#f47521", "#4a1a00", "US", { name: "Crunchyroll" }),
        C("jiohotstar", "#7b3cff", "#0b1f6b", "India", { white: 1, name: "JioHotstar" }),
        C("zee5", "#a438e8", "#2a0a40", "India", { white: 1, name: "ZEE5" }),
      ], more: [] },
    { id: "streaming", title: "Streaming", mode: "Rows", kind: "Brand",
      rails: ["Top 10 Today", "New This Month", "Popular", "Originals", "Top Rated", "Coming Soon"],
      tiles: [
        B("streaming-services--netflix", "netflix", "#e50914", { name: "Netflix", hy: "30%", lw: "64cqw", lh: "19cqw" }),
        B("streaming-services--prime-video", "prime-video", "#1a98ff", { name: "Prime Video", hy: "28%", lw: "58cqw", lh: "20cqw" }),
        B("streaming-services--disney-plus", "disney-plus", "#3a5cff", { name: "Disney+", hy: "29%", lw: "50cqw", lh: "26cqw" }),
        B("streaming-services--hbo-max", "hbo-max", "#9b3bff", { name: "HBO Max", hy: "28%", lw: "60cqw", lh: "17cqw" }),
        B("streaming-services--apple-tv", "apple-tv", "#a8a8b8", { name: "Apple TV", hy: "24%", lw: "42cqw", lh: "21cqw", py: "6%" }),
        B("streaming-services--crunchyroll", "crunchyroll", "#f47521", { name: "Crunchyroll", hy: "26%", lw: "64cqw", lh: "17cqw" }),
        B("streaming-services--jiohotstar", "jiohotstar", "#7b3cff", { name: "JioHotstar", hy: "27%", lw: "56cqw", lh: "21cqw" }),
      ],
      more: ["Paramount+", "Hulu", "Peacock", "MUBI", "SonyLIV", "ZEE5", "aha", "Sun NXT", "Hoichoi"] },
    { id: "universes", title: "Universes", mode: "Rows", kind: "Saga",
      rails: ["Films in story order", "Series", "Specials and shorts"],
      tiles: [
        S("uni--mcu", "Marvel", "#e62429", { kick: "Cinematic Universe", hy: "30%" }),
        { t: "brand", k: "uni--star-wars", logo: "uni--star-wars", ac: "#ffb020", name: "Star Wars", hy: "32%", lw: "50cqw", lh: "26cqw", white: true },
        { t: "brand", k: "uni--middle-earth", logo: "uni--middle-earth", ac: "#d9a441", name: "Middle-earth", hy: "28%", lw: "78cqw", lh: "20cqw" },
        S("uni--wizarding-world", ["Wizarding", "World"], "#7aa6ff", { hy: "36%", fs: .17 }),
        S("uni--spy-universe", "Spy Universe", "#ff9d2e", { kick: "YRF", hy: "30%" }),
        S("uni--kgf", "K.G.F", "#ffb347", { hy: "38%" }),
      ],
      more: ["DC", "James Bond", "Mission: Impossible", "Fast & Furious", "John Wick", "Jurassic", "MonsterVerse", "Dune",
             "Pixar", "Studio Ghibli", "Lokesh Cinematic Universe", "Cop Universe", "Horror-Comedy Universe", "Baahubali",
             "Indian Franchises"] },
    { id: "genres", title: "Genres", mode: "Rows", kind: "Scene",
      rails: ["Trending", "Popular", "New", "Top Rated", "Hidden Gems", "Classics"],
      tiles: [
        S("genres--action", "Action", "#ff7a1a", { hy: "33%" }),
        S("genres--horror", "Horror", "#ff2a1a", { hy: "50%" }),
        S("genres--sci-fi", "Sci-Fi", "#39c6ff", { hy: "26%", py: "10%", z: 1.0 }),
        S("genres--thriller", "Thriller", "#ffd23f", { hy: "34%" }),
        S("genres--romance", "Romance", "#ff6b8b", { hy: "36%" }),
        S("genres--comedy", "Comedy", "#ffd166", { hy: "32%" }),
        S("genres--drama", "Drama", "#c9a2ff", { hy: "34%" }),
      ],
      more: ["Crime", "Fantasy", "Mystery", "Animation", "Documentary"] },
    { id: "indian", title: "Indian Cinema", mode: "Rows", kind: "Scene",
      rails: ["In Cinemas Now", "New on Streaming", "Popular", "Blockbusters", "Top Rated", "Series", "Classics"],
      tiles: [
        S("ind--bollywood", "Bollywood", "#ff7aa8", { kick: "हिन्दी", script: 1, hy: "34%" }),
        S("around-the-world--indian", "Tollywood", "#ff9a3c", { kick: "తెలుగు", script: 1, hy: "30%" }),
        S("ind--kollywood", "Kollywood", "#ff5a1f", { kick: "தமிழ்", script: 1, hy: "62%" }),
        S("ind--mollywood", "Mollywood", "#5fd38d", { kick: "മലയാളം", script: 1, hy: "30%" }),
        S("ind--sandalwood", "Sandalwood", "#ff6a2a", { kick: "ಕನ್ನಡ", script: 1, hy: "30%" }),
        S("ind--bengali", "Bengali", "#e8e2d0", { kick: "বাংলা", script: 1, hy: "40%" }),
      ],
      more: ["Marathi", "Punjabi"] },
    { id: "world", title: "Around the World", mode: "Rows", kind: "Scene",
      rails: ["Trending", "Popular", "New", "Top Rated", "Series"],
      tiles: [
        S("around-the-world--african", "African", "#ffb000", { kick: "Kenya · Nigeria · South Africa", hy: "32%" }),
        S("around-the-world--k-drama", "K-Drama", "#ff5fa2", { kick: "한국 드라마", script: 1, hy: "38%" }),
        S("around-the-world--anime", "Anime", "#ff4f6d", { kick: "アニメ", script: 1, hy: "32%" }),
        S("around-the-world--japanese", "Japanese", "#ff6b6b", { kick: "日本", script: 1, hy: "32%" }),
        S("around-the-world--spanish", "Spanish", "#ffcc33", { kick: "Español", hy: "30%" }),
        S("around-the-world--turkish", "Turkish", "#ff3b3b", { kick: "Türkçe", hy: "30%" }),
        S("around-the-world--french", "French", "#7aa6ff", { kick: "Français", hy: "30%" }),
      ],
      more: ["Chinese", "Nordic Noir", "British"] },
    { id: "moods", title: "Moods & Themes", mode: "Grid, All tab", kind: "Scene",
      rails: ["Popular", "Top Rated", "Series"],
      tiles: [
        S("moods-and-themes--christmas", "Christmas", "#ff4d4d", { hy: "30%" }),
        S("mood--feel-good", "Feel-Good", "#ffcc33", { hy: "30%" }),
        S("mood--mind-benders", "Mind-Benders", "#33ff99", { hy: "28%" }),
        S("moods-and-themes--heists", "Heists", "#e8c15a", { hy: "24%" }),
        S("moods-and-themes--true-crime", "True Crime", "#ff3b3b", { hy: "32%" }),
        S("moods-and-themes--spies", "Spies", "#7fd1ff", { hy: "30%" }),
        S("moods-and-themes--superheroes", "Superheroes", "#4d7dff", { hy: "30%" }),
      ],
      more: ["Date Night", "Edge of Your Seat", "Laugh Out Loud", "Tearjerkers", "Family Night", "Time Travel",
             "True Stories", "Space", "Zombies"] },
    { id: "stars", title: "Stars", mode: "Rows", kind: "Portrait",
      rails: ["Essentials", "Newest", "Top Rated"],
      tiles: [
        P("lupita-nyongo", "Nyong’o", "#ffb000", { kick: "Lupita", pk: "star--lupita-nyongo" }),
        P("shah-rukh-khan", "Khan", "#ff7a1a", { kick: "Shah Rukh", pk: "star--shah-rukh-khan" }),
        P("zendaya", "Zendaya", "#ff6fa8", { pk: "star--zendaya" }),
        P("prabhas", "Prabhas", "#e8b46a", { pk: "star--prabhas" }),
        P("denzel-washington", "Washington", "#d4a05a", { kick: "Denzel", pk: "star--denzel-washington" }),
        P("rajinikanth", "Rajinikanth", "#ffcc00", { pk: "star--rajinikanth" }),
      ],
      more: ["Allu Arjun", "Deepika Padukone", "Vijay", "Mohanlal", "Tom Cruise", "Keanu Reeves", "Margot Robbie",
             "Pedro Pascal", "Viola Davis", "Leonardo DiCaprio"] },
    { id: "directors", title: "Directors", mode: "Rows", kind: "Portrait",
      rails: ["Essentials", "Newest", "Top Rated"],
      tiles: [
        P("christopher-nolan", "Nolan", "#9ab8d8", { kick: "Christopher", pk: "dir--christopher-nolan", bw: 1 }),
        P("ss-rajamouli", "Rajamouli", "#ff9a3c", { kick: "S. S.", pk: "dir--ss-rajamouli", bw: 1 }),
        P("wanuri-kahiu", "Kahiu", "#ff5fa2", { kick: "Wanuri", pk: "dir--wanuri-kahiu", bw: 1 }),
        P("denis-villeneuve", "Villeneuve", "#ff8a3d", { kick: "Denis", pk: "dir--denis-villeneuve", bw: 1 }),
        P("bong-joon-ho", "Bong", "#8fd18f", { kick: "Joon-ho", pk: "dir--bong-joon-ho", bw: 1 }),
        P("mani-ratnam", "Ratnam", "#e6c27a", { kick: "Mani", pk: "dir--mani-ratnam", bw: 1 }),
      ],
      more: ["Quentin Tarantino", "Martin Scorsese", "Steven Spielberg", "Hayao Miyazaki", "Greta Gerwig",
             "Lokesh Kanagaraj", "Sanjay Leela Bhansali", "Rajkumar Hirani"] },
    { id: "canon", title: "The Canon", mode: "Grid, All tab", kind: "Scene",
      rails: ["The list, in its own order"],
      tiles: [
        S("the-canon--imdb-top-250", "IMDb", "#f5c518", { kick: "Top 250", hy: "30%", nocase: 1 }),
        S("the-canon--best-picture", "Best Picture", "#d4af37", { kick: "The Oscars", hy: "30%" }),
        S("canon--letterboxd-250", "Letterboxd", "#40bcf4", { kick: "Top 250", hy: "26%" }),
        S("the-canon--a24", "A24", "#f2f2f2", { hy: "32%" }),
        S("canon--palme-dor", "Palme d’Or", "#e3b04b", { kick: "Cannes", hy: "32%" }),
      ],
      more: ["Criterion"] },
    { id: "decades", title: "Decades", mode: "Grid, All tab", kind: "Scene",
      rails: ["Most Watched", "Top Rated", "Series"],
      tiles: [
        S("decades--70s", "’70s", "#ff9f43", { hy: "40%" }),
        S("decades--80s", "’80s", "#ff3cac", { hy: "36%" }),
        S("decades--90s", "’90s", "#b06bff", { hy: "24%" }),
        S("decades--2000s", "2000s", "#4cc9f0", { hy: "34%" }),
        S("decades--2010s", "2010s", "#7b61ff", { hy: "30%" }),
        S("decades--2020s", "2020s", "#ffd166", { hy: "32%" }),
      ], more: [] },
  ];

  /* Placement baked from tune.html (V5.place on every drawn tile): name height, framing, and whether the name
     had to come in front. Regenerate with: WAITREADY=1 DUMP=1 node build/shot.cjs <served tune.html> out.jpg */
  const PLACE = {"streaming-services--netflix":{"hy":28,"z":1.14,"px":0.06,"py":0.06,"fore":false},"streaming-services--prime-video":{"hy":48,"z":1.14,"px":0.06,"py":0,"fore":false},"streaming-services--disney-plus":{"hy":30,"z":1.14,"px":0.06,"py":0.06,"fore":true},"streaming-services--hbo-max":{"hy":24,"z":1.14,"px":0.06,"py":0,"fore":false},"streaming-services--apple-tv":{"hy":26,"z":1.14,"px":0,"py":0.06,"fore":false},"streaming-services--crunchyroll":{"hy":56,"z":1.14,"px":-0.06,"py":0,"fore":true},"streaming-services--jiohotstar":{"hy":72,"z":1.14,"px":0.06,"py":0,"fore":true},"uni--mcu":{"hy":28,"z":1.14,"px":-0.06,"py":0.06,"fore":false},"uni--star-wars":{"hy":32,"z":1.14,"px":0.06,"py":0,"fore":false},"uni--middle-earth":{"hy":28,"z":1.04,"px":0,"py":0,"fore":false},"uni--wizarding-world":{"hy":36,"z":1.14,"px":0,"py":0.06,"fore":true},"uni--spy-universe":{"hy":32,"z":1.04,"px":0,"py":0,"fore":true},"uni--kgf":{"hy":28,"z":1.14,"px":-0.06,"py":0.06,"fore":true},"genres--action":{"hy":28,"z":1.14,"px":0,"py":0.06,"fore":false},"genres--horror":{"hy":46,"z":1.14,"px":0.06,"py":0,"fore":false},"genres--sci-fi":{"hy":26,"z":1.14,"px":0.06,"py":0.06,"fore":true},"genres--thriller":{"hy":28,"z":1.14,"px":-0.06,"py":0.06,"fore":false},"genres--romance":{"hy":34,"z":1.14,"px":0,"py":0.06,"fore":false},"genres--comedy":{"hy":24,"z":1.04,"px":0,"py":0,"fore":false},"genres--drama":{"hy":24,"z":1.04,"px":0,"py":0,"fore":false},"ind--bollywood":{"hy":32,"z":1.14,"px":-0.06,"py":0.06,"fore":false},"around-the-world--indian":{"hy":52,"z":1.04,"px":0,"py":0,"fore":false},"ind--kollywood":{"hy":34,"z":1.14,"px":0,"py":0.06,"fore":false},"ind--mollywood":{"hy":20,"z":1.04,"px":0,"py":0,"fore":false},"ind--sandalwood":{"hy":18,"z":1.14,"px":0.06,"py":0.06,"fore":true},"ind--bengali":{"hy":40,"z":1.14,"px":0.06,"py":0,"fore":false},"around-the-world--african":{"hy":28,"z":1.04,"px":0,"py":0,"fore":false},"around-the-world--k-drama":{"hy":52,"z":1.1,"px":0,"py":-0.04,"fore":false},"around-the-world--anime":{"hy":72,"z":1.1,"px":0,"py":-0.04,"fore":true},"around-the-world--japanese":{"hy":22,"z":1.14,"px":0,"py":0.06,"fore":false},"around-the-world--spanish":{"hy":30,"z":1.14,"px":0.06,"py":0,"fore":false},"around-the-world--turkish":{"hy":28,"z":1.14,"px":0.06,"py":0.06,"fore":true},"around-the-world--french":{"hy":30,"z":1.04,"px":0,"py":0,"fore":false},"moods-and-themes--christmas":{"hy":30,"z":1.04,"px":0,"py":0,"fore":false},"mood--feel-good":{"hy":16,"z":1.14,"px":0,"py":0.06,"fore":false},"mood--mind-benders":{"hy":20,"z":1.14,"px":-0.06,"py":0,"fore":false},"moods-and-themes--heists":{"hy":24,"z":1.14,"px":0,"py":0.06,"fore":true},"moods-and-themes--true-crime":{"hy":32,"z":1.04,"px":0,"py":0,"fore":false},"moods-and-themes--spies":{"hy":28,"z":1.04,"px":0,"py":0,"fore":false},"moods-and-themes--superheroes":{"hy":16,"z":1.14,"px":0.06,"py":0.06,"fore":false},"lupita-nyongo":{"hy":60,"z":1.04,"px":0,"py":0,"fore":false},"shah-rukh-khan":{"hy":54,"z":1.04,"px":0,"py":0,"fore":false},"zendaya":{"hy":56,"z":1.04,"px":0,"py":0,"fore":false},"prabhas":{"hy":52,"z":1.04,"px":0,"py":0,"fore":false},"denzel-washington":{"hy":56,"z":1.04,"px":0,"py":0,"fore":false},"rajinikanth":{"hy":40,"z":1.04,"px":0,"py":0,"fore":false},"christopher-nolan":{"hy":62,"z":1.04,"px":0,"py":0,"fore":false},"ss-rajamouli":{"hy":34,"z":1.04,"px":0,"py":0,"fore":false},"wanuri-kahiu":{"hy":34,"z":1.04,"px":0,"py":0,"fore":false},"denis-villeneuve":{"hy":60,"z":1.04,"px":0,"py":0,"fore":false},"bong-joon-ho":{"hy":48,"z":1.04,"px":0,"py":0,"fore":false},"mani-ratnam":{"hy":42,"z":1.04,"px":0,"py":0,"fore":false},"the-canon--imdb-top-250":{"hy":68,"z":1.14,"px":0.06,"py":0,"fore":true},"the-canon--best-picture":{"hy":24,"z":1.14,"px":0.06,"py":0.06,"fore":false},"canon--letterboxd-250":{"hy":18,"z":1.14,"px":0,"py":0.06,"fore":false},"the-canon--a24":{"hy":36,"z":1.14,"px":0.06,"py":0.06,"fore":false},"canon--palme-dor":{"hy":20,"z":1.14,"px":0,"py":0.06,"fore":false},"decades--70s":{"hy":40,"z":1.1,"px":0,"py":-0.04,"fore":false},"decades--80s":{"hy":68,"z":1.14,"px":-0.06,"py":0,"fore":false},"decades--90s":{"hy":32,"z":1.14,"px":0.06,"py":0.06,"fore":true},"decades--2000s":{"hy":36,"z":1.04,"px":0,"py":0,"fore":false},"decades--2010s":{"hy":26,"z":1.14,"px":0,"py":0.06,"fore":true},"decades--2020s":{"hy":24,"z":1.14,"px":0,"py":0.06,"fore":false}};

  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function nameBlock(t) {
    const lines = Array.isArray(t.name) ? t.name : [t.name];
    const kick = t.kick ? `<i class="kick${t.script ? " script" : ""}">${esc(t.kick)}</i>` : "";
    const fw = t.fw || (t.t === "person" ? .56 : .86), fs = t.fs || (t.t === "person" ? .2 : .24);
    const fits = lines.map((l) => `<span class="fit${t.nocase ? " nocase" : ""}" data-fw="${fw}" data-fs="${fs}">${esc(l)}</span>`).join("");
    return `<div class="lyr name"><div class="nm">${kick}${fits}</div></div>`;
  }

  function vars(t) {
    const v = [`--ac:${t.ac || "#fff"}`];
    for (const [k, css] of [["hy", "--hy"], ["hx", "--hx"], ["py", "--py"], ["pxo", "--pxo"], ["z", "--z"], ["lw", "--lw"], ["lh", "--lh"],
                            ["pr", "--pr"], ["ph", "--ph"], ["pdy", "--pdy"], ["pb", "--pb"], ["c1", "--c1"], ["c2", "--c2"], ["al", "--al"]])
      if (t[k] !== undefined) v.push(`${css}:${t[k]}`);
    return v.join(";");
  }

  function html(t, base = "img/") {
    const pl = !t.base && !window.V5_RETUNE && PLACE[t.k];
    if (pl) t = { ...t, hy: pl.hy + "%", z: pl.z, pxo: pl.px * 100 + "%", py: pl.py * 100 + "%", fore: pl.fore };
    const label = Array.isArray(t.name) ? t.name.join(" ") : t.name;
    const fin = `<div class="lyr sweep"></div>`;
    if (t.t === "chart") {
      return `<div class="hl t-chart${t.ke ? " ke" : ""}" style="${vars(t)}" role="img" aria-label="Top 10 today, ${esc(label)}">
        <div class="lyr bgc"></div><div class="lyr num"><span>10</span></div>${fin}
        <div class="lyr front"><div class="stack"><i class="kick">Top 10 · <b>${esc(t.where)}</b></i>
        <img class="lg${t.white ? " white" : ""}" src="${base}l/${t.logo}.webp" alt=""></div></div><div class="lyr fin"></div></div>`;
    }
    const pb = t.base || base;
    const plate = `<div class="lyr plate"><img src="${pb}p/${t.k}.webp" alt="" decoding="async"></div><div class="lyr glow"></div>`;
    let name;
    if (t.t === "brand") {
      name = `<div class="lyr name"><div class="nm"><img class="lg${t.white ? " white" : ""}" src="${base}l/${t.logo}.webp" alt=""></div></div>`;
    } else {
      name = nameBlock(t);
    }
    const subj = t.t === "person"
      ? `<div class="lyr subj"><img class="pt" src="${base}c/${t.pk}.webp" alt="" decoding="async"></div>`
      : `<div class="lyr subj"><img class="reg" src="${pb}c/${t.k}.webp" alt="" decoding="async"></div>`;
    const cls = `hl t-${t.t}${t.bw ? " bw" : ""}${t.fore ? " fore" : ""}`;
    return `<div class="${cls}" data-id="${t.k}" data-lim="${t.t === "brand" ? .015 : .26}" style="${vars(t)}" role="img" aria-label="${esc(label)}">${plate}${name}${fin}${subj}<div class="lyr fin"></div></div>`;
  }

  /* Every name is set to the same width (fw of the tile) by moving Mona Sans's width axis between 75 and 125;
     only if the word is still too wide at 75 does the size come down. Sizes are stored in cqw, so a fitted
     tile stays fitted at any size. */
  function fit(root = document) {
    for (const s of root.querySelectorAll(".hl .fit:not([data-done])")) {
      const tile = s.closest(".hl");
      const W = tile.clientWidth;
      if (!W) continue;
      const fw = +s.dataset.fw, fsMax = +s.dataset.fs;
      let fs = fsMax, wd = 100;
      s.style.fontSize = fs * 100 + "cqw";
      for (let i = 0; i < 28; i++) {
        s.style.fontStretch = wd + "%";
        const r = (W * fw) / (s.offsetWidth || 1);
        if (Math.abs(r - 1) < .004) break;
        const next = Math.max(75, Math.min(125, wd * r));
        if (next === wd || (next === 75 && r < 1)) { fs *= r; s.style.fontSize = fs * 100 + "cqw"; if (next === 75) wd = 75; continue; }
        if (next === 125 && r > 1) { wd = 125; s.style.fontStretch = "125%"; fs = Math.min(fsMax * 1.12, fs * r); s.style.fontSize = fs * 100 + "cqw"; continue; }
        wd = next;
      }
      s.dataset.done = "1";
    }
  }

  /* Hover: layers follow the pointer at their own depth, the plate pushes in and one light pass crosses the name. */
  function wire(root = document) {
    for (const el of root.querySelectorAll(".hl:not([data-wired])")) {
      el.dataset.wired = "1";
      el.addEventListener("pointerenter", () => { el.classList.remove("on"); void el.offsetWidth; el.classList.add("on"); el.style.setProperty("--push", 1); });
      el.addEventListener("pointermove", (e) => {
        const r = el.getBoundingClientRect();
        el.style.setProperty("--mx", (((e.clientX - r.left) / r.width) * 2 - 1).toFixed(3));
        el.style.setProperty("--my", (((e.clientY - r.top) / r.height) * 2 - 1).toFixed(3));
      });
      el.addEventListener("pointerleave", () => { el.style.setProperty("--mx", 0); el.style.setProperty("--my", 0); el.style.setProperty("--push", 0); });
    }
  }

  /* Placement: how much of the name does the star cover? The subject's alpha is drawn into a small grid at
     its on-screen position; each letter (or the logo's own alpha) is tested against it at every height from
     16% to 84%. The pick keeps coverage under the limit (22% for names, 12% for logos), hides no more than
     one letter in five, keeps a little overlap for depth (about 10%) and stays near the designer's hint.
     When no height passes, the name goes in front of the star. Returns {id: {hy, cov, hidden, front}}. */
  async function place(root = document) {
    const GW = 192, GH = 108, out = {};
    const FRAMES = [[1.04, 0, 0, 0], [1.14, -.06, 0, .05], [1.14, .06, 0, .05], [1.14, 0, .06, .05],
                    [1.14, -.06, .06, .07], [1.14, .06, .06, .07], [1.1, 0, -.04, .05]];
    const tiles = [...root.querySelectorAll(".hl[data-id]")].filter((t) => !t.classList.contains("t-chart"));
    for (const tile of tiles) {
      const subj = tile.querySelector(".subj img");
      if (!subj) continue;
      await subj.decode().catch(() => null);
      if (!subj.naturalWidth) continue;  // its art did not load: nothing to measure
      const reg = subj.classList.contains("reg");
      const tr = tile.getBoundingClientRect(), sx = GW / tr.width, sy = GH / tr.height;
      const draw = (frame) => {
        const cv = document.createElement("canvas"); cv.width = GW; cv.height = GH;
        const cx = cv.getContext("2d", { willReadFrequently: true });
        if (reg) {
          const [z, px, py] = frame;
          cx.translate(GW / 2 + px * GW, GH / 2 + py * GH); cx.scale(z, z);
          cx.drawImage(subj, -GW / 2, -GH / 2, GW, GH);
        } else {
          const sr = subj.getBoundingClientRect();
          cx.drawImage(subj, (sr.left - tr.left) * sx, (sr.top - tr.top) * sy, sr.width * sx, sr.height * sy);
        }
        return cx.getImageData(0, 0, GW, GH).data;
      };
      const nm = tile.querySelector(".nm"), nr = nm.getBoundingClientRect();
      const hy0 = (nr.top + nr.height / 2 - tr.top) / tr.height;
      let ink = [];
      const logo = nm.querySelector("img.lg");
      if (logo) {
        await logo.decode().catch(() => null);
        if (!logo.naturalWidth) continue;
        const lr = logo.getBoundingClientRect(), ar = logo.naturalWidth / logo.naturalHeight;
        let w = lr.width, h = lr.width / ar; if (h > lr.height) { h = lr.height; w = h * ar; }
        const lx = lr.left + (lr.width - w) / 2, ly = lr.top + (lr.height - h) / 2;
        const lc = document.createElement("canvas"); lc.width = GW; lc.height = GH;
        const lx2 = lc.getContext("2d", { willReadFrequently: true });
        lx2.drawImage(logo, (lx - tr.left) * sx, (ly - tr.top) * sy, w * sx, h * sy);
        const L = lx2.getImageData(0, 0, GW, GH).data, pts = [];
        for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { const a = L[(y * GW + x) * 4 + 3] / 255; if (a > .3) pts.push([x, y, a]); }
        ink = [{ pts }];
      } else {
        for (const f of nm.querySelectorAll(".fit")) {
          const txt = f.firstChild, n = txt.textContent.length;
          for (let i = 0; i < n; i++) {
            if (/[\s.’'\-]/.test(txt.textContent[i])) continue;
            const rg = document.createRange(); rg.setStart(txt, i); rg.setEnd(txt, i + 1);
            const b = rg.getBoundingClientRect(), pts = [];
            const x0 = Math.round((b.left - tr.left + b.width * .12) * sx), x1 = Math.round((b.right - tr.left - b.width * .12) * sx);
            const y0 = Math.round((b.top - tr.top + b.height * .16) * sy), y1 = Math.round((b.bottom - tr.top - b.height * .1) * sy);
            for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) pts.push([x, y, 1]);
            ink.push({ pts });
          }
        }
      }
      const nLetters = logo ? 1 : ink.length, lim = +tile.dataset.lim;
      const allowHidden = logo || nLetters <= 4 ? 0 : 1;
      const half = (nr.height / tr.height) / 2;
      let best = null;
      for (const frame of (reg ? FRAMES : [FRAMES[0]])) {
        const A = draw(frame);
        let area = 0; for (let i = 3; i < A.length; i += 4) area += A[i]; area /= 255 * GW * GH;
        const alpha = (x, y) => (x < 0 || y < 0 || x >= GW || y >= GH) ? 0 : A[(y * GW + x) * 4 + 3] / 255;
        for (let hy = .16; hy <= .84001; hy += .02) {
          if (hy - half < .05 || hy + half > .95) continue;
          const dy = Math.round((hy - hy0) * GH);
          let cov = 0, tot = 0, hidden = 0, gone = 0, ends = 0;
          ink.forEach((g, i) => {
            let c = 0, t = 0;
            for (const [x, y, a] of g.pts) { t += a; c += a * alpha(x, y + dy); }
            cov += c; tot += t;
            const f = t ? c / t : 0;
            if (f > (nLetters <= 4 ? .35 : .5)) hidden++;
            if (f > .7) gone++;
            if (!logo && (i === 0 || i === ink.length - 1) && f > .2) ends++;
          });
          cov = tot ? cov / tot : 0;
          const ok = cov <= lim && hidden <= allowHidden && !gone && !ends;
          const cost = (ok ? 0 : 100 + cov * 10 + hidden) + Math.abs(cov - (logo ? .05 : .12)) * 2 + Math.abs(hy - hy0) * .6 + frame[3]
            + Math.max(0, .16 - area) * 3;
          if (!best || cost < best.cost) best = { hy, cov, hidden, ok, cost, frame, area };
        }
      }
      const [z, px, py] = best.frame;
      const r = { hy: Math.round(best.hy * 100), cov: +best.cov.toFixed(3), hidden: best.hidden, front: !best.ok, z, px, py,
                  cost: +best.cost.toFixed(3), area: +best.area.toFixed(3) };
      tile.style.setProperty("--hy", r.hy + "%");
      if (reg) { tile.style.setProperty("--z", z); tile.style.setProperty("--pxo", px * 100 + "%"); tile.style.setProperty("--py", py * 100 + "%"); }
      tile.classList.toggle("fore", r.front);
      out[tile.dataset.id] = r;
    }
    return out;
  }

  window.V5 = { ROWS, html, fit, wire, place };
})();
