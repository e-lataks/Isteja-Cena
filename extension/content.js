const SERIES = [
  [/hrušč|хрущ/, 1962], [/lit|лит/, 1978], [/staļin|сталин/, 1953],
  [/p\.\s*kara|дов/, 1930], [/renov|рекон/, 1930], [/jaun|нов/, 2018],
  [/ģim|сем/, 1980], [/spec|спец/, 1985], [/priv|ч\.\s*дом/, 1995],
  [/103/, 1980], [/104/, 1975], [/119/, 1985], [/467/, 1972], [/602/, 1982],
  [/316/, 1958], [/318/, 1960],
];
const MATERIALS = [
  [/ķieģeļ|кирпич|mūra|каменн/, "kiegelis"], [/panel|панел|monol|монол/, "betons"],
  [/kok|дерев/, "koks"], [/blok|блоч|gāzbet|газобет/, "vieglbetons"],
];
const STREET_SUFFIX = /\s+(iela|gatve|prospekts|bulvaris|soseja|laukums|krastmala|aleja|dambis|linija|cels)$/;
const CYRILLIC = {
  а: "a", б: "b", в: "v", г: "g", д: "d", е: "e", ё: "jo", ж: "z", з: "z", и: "i", й: "j", к: "k",
  л: "l", м: "m", н: "n", о: "o", п: "p", р: "r", с: "s", т: "t", у: "u", ф: "f", х: "h", ц: "c",
  ч: "c", ш: "s", щ: "s", ъ: "", ы: "i", ь: "", э: "e", ю: "ju", я: "ja",
};

function streetKey(street) {
  const latin = street.toLowerCase().replace(/[а-яё]/g, (ch) => CYRILLIC[ch]);
  const plain = latin.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  return plain.replace(STREET_SUFFIX, "").trim();
}

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);
}

function cell(id) {
  const el = document.getElementById(id);
  return el ? el.innerText.trim() : "";
}

function firstNumber(text) {
  const m = text.replace(/\s/g, "").replace(",", ".").match(/-?\d+(\.\d+)?/);
  return m ? parseFloat(m[0]) : null;
}

function match(text, table) {
  const t = text.toLowerCase();
  const hit = table.find(([re]) => re.test(t));
  return hit ? hit[1] : null;
}

function readAd() {
  const priceText = cell("tdo_8");
  const title = (document.querySelector(".headtitle") || {}).innerText || "";
  const [floor, floors] = cell("tdo_4").split("/").map(firstNumber);
  const series = cell("tdo_6");
  return {
    isSale: priceText !== "" && !/\/(mēn|мес|dien|сут|ned|нед)/i.test(priceText) && !/izīrē|сдают/i.test(title),
    isRiga: /rīga|рига/i.test(cell("tdo_20")),
    price: firstNumber(priceText),
    area: firstNumber(cell("tdo_3")),
    rooms: firstNumber(cell("tdo_1")),
    floor: floor ?? null,
    floors: floors ?? null,
    street: cell("tdo_11").replace(/\[.*\]/, "").replace(/\s+\d.*$/, "").trim(),
    series,
    buildYear: match(series, SERIES),
    renovated: /renov|рекон/i.test(series) ? 1 : 0,
    material: match(cell("tdo_2"), MATERIALS) || "cits",
  };
}

function postalCode(street, model) {
  const key = streetKey(street);
  return model.streets[key] || model.streets_last_word[key.split(" ").pop()] || null;
}

function streetPrice(ad, model) {
  const key = `${ad.postalCode}|${streetKey(ad.street)}`;
  return model.street_m2[key] ?? model.zip_m2[ad.postalCode] ?? model.overall_m2;
}

function predictM2(row, model) {
  const x = [];
  for (const c of model.categorical) {
    const value = row[c.col] ?? c.fill;
    for (const cat of c.cats) x.push(value === cat ? 1 : 0);
  }
  for (const n of model.numeric) x.push(row[n.col] ?? n.fill);
  let total = model.baseline;
  for (const t of model.trees) {
    let i = 0;
    while (t.f[i] >= 0) i = x[t.f[i]] <= t.t[i] ? t.l[i] : t.r[i];
    total += t.v[i];
  }
  return total;
}

function predict(ad, model) {
  const now = new Date();
  const row = {
    postal_code: ad.postalCode,
    material_group: ad.material,
    area: ad.area, rooms: ad.rooms, floor: ad.floor, building_floors: ad.floors,
    is_first_floor: ad.floor === 1 ? 1 : 0,
    is_last_floor: ad.floor !== null && ad.floor === ad.floors ? 1 : 0,
    build_year: ad.buildYear, renovated: ad.renovated,
    months: (now.getFullYear() - 2021) * 12 + now.getMonth(),
    street_m2: streetPrice(ad, model),
  };
  return predictM2(row, model) * ad.area;
}

function check(ad) {
  const missing = [];
  if (!ad.area) missing.push("platība");
  if (!ad.rooms) missing.push("istabu skaits");
  if (ad.floor === null) missing.push("stāvs");
  if (!ad.street) missing.push("iela");
  const errors = [];
  if (ad.area && (ad.area < 15 || ad.area > 250)) errors.push("platība ārpus 15–250 m²");
  if (ad.floor !== null && ad.floor < 1) errors.push("pagraba stāvu modelis nevērtē");
  if (ad.floor !== null && ad.floors !== null && ad.floor > ad.floors) errors.push("stāvs lielāks par stāvu skaitu");
  return { missing, errors };
}

function euro(x) {
  return String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " €";
}

function render(html, kind) {
  const box = document.createElement("div");
  box.id = "istacena-box";
  box.className = "istacena istacena-" + kind;
  box.innerHTML = '<div class="istacena-title">ĪstāCena</div>' + html;
  const anchor = document.getElementById("tdo_8")?.closest("table") || document.getElementById("msg_div_msg");
  anchor.insertAdjacentElement("afterend", box);
}

function run(model) {
  if (!document.getElementById("tdo_8")) return;
  const ad = readAd();
  if (!ad.isSale) return;
  if (!ad.isRiga) return render("<p>Modelis darbojas tikai Rīgas dzīvokļiem.</p>", "info");

  const { missing, errors } = check(ad);
  if (missing.length) return render(`<p>Trūkst datu: ${missing.join(", ")}. Cenu nevar novērtēt.</p>`, "error");
  if (errors.length) return render(`<p>Nevar novērtēt: ${errors.join("; ")}.</p>`, "error");

  ad.postalCode = postalCode(ad.street, model);
  const predicted = predict(ad, model);
  const spread = model.quality.MdAPE_proc / 100;
  const warnings = [];
  if (!ad.postalCode) warnings.push(`iela „${escapeHtml(ad.street)}” nav atpazīta`);
  if (!ad.buildYear) warnings.push("nezināma sērija, mājas gads pieņemts vidējais");
  if (ad.buildYear && ad.buildYear < 1945) warnings.push("pirmskara mājām precizitāte zemāka");
  if (predicted > 250000) warnings.push("dārgiem dzīvokļiem prognoze var būt par zemu");
  if (ad.area > 150) warnings.push("ļoti liels dzīvoklis");

  let verdict = "";
  if (ad.price) {
    const diff = (ad.price - predicted) / predicted * 100;
    const label = diff > 10 ? "dārgāk par tirgu" : diff < -10 ? "lētāk par tirgu" : "atbilst tirgum";
    const kind = diff > 10 ? "up" : diff < -10 ? "down" : "ok";
    verdict = `<p class="istacena-verdict istacena-${kind}">Sludinājuma cena ir par ${diff > 0 ? "+" : ""}${Math.round(diff)} % — ${label}</p>`;
  }
  render(
    `<p class="istacena-price">Prognozētā darījuma cena: <b>${euro(predicted)}</b> (${euro(predicted / ad.area)}/m²)</p>` +
    `<p class="istacena-range">Aptuvenais diapazons: ${euro(predicted * (1 - spread))} – ${euro(predicted * (1 + spread))}</p>` +
    verdict +
    (warnings.length ? `<p class="istacena-warn">⚠ Zemāka precizitāte: ${warnings.join("; ")}.</p>` : "") +
    `<p class="istacena-note">Balstīts uz VZD darījumu datiem (CC BY 4.0). Nav profesionāls vērtējums.</p>`,
    warnings.length ? "warn" : "ok"
  );
}

if (typeof ISTA_MODEL !== "undefined" && typeof document !== "undefined") run(ISTA_MODEL);
