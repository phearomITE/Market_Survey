// CMFB Market Survey — Full Production Cloudflare Worker (Frontend + REST API + D1 + KV)
// Admin Telegram ID with full platform access: 5400514256
// All other users see ONLY: New Survey + Submission History

const ADMIN_TELEGRAM_IDS = new Set([5400514256]);
const MINI_APP_URL = "https://cmfb-market-survey.cmfb-survey.workers.dev";
const DIRECT_MINI_APP_LINK = "https://t.me/Mini_App_Survey_Market_Bot?startapp=survey";

// ==================== V2 REPORT CATALOG & WEEKLY DON'T / NO COMPROMISE ====================
const NCP_STOCK_ITEMS = [
  { key: "cb_lite_ncp", label: "CB LITE NCP" },
  { key: "wurkz_ncp", label: "WURKZ NCP" },
  { key: "dazz_ncp", label: "DAZZ NCP" },
  { key: "exprez_can_ncp", label: "EXPREZ Can NCP" },
  { key: "ize_cola_500_ncp", label: "IZE COLA 500ml NCP" },
];

const CMFB_OWN_PRODUCTS = [
  { cmfb: "CBC 4.4", cat: "Beer Original", comps: ["GB Original"] },
  { cmfb: "CB Original", cat: "Beer Original", comps: ["GB Original"] },
  { cmfb: "CB LITE", cat: "Beer Lite", comps: ["GB SNOW", "HANUMAN LITE", "Krud LITE", "Greet LITE"] },
  { cmfb: "CB BLACK", cat: "Beer Black", comps: ["Hanuman Black"] },
  { cmfb: "WURKZ", cat: "Energy Drink", comps: ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"] },
  { cmfb: "CAMBODIA ED", cat: "Energy Drink", comps: ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"] },
  { cmfb: "DAZZ", cat: "Energy Drink", comps: ["BACCHUSE", "Dragon"] },
  { cmfb: "DAZZ Zero Sugar", cat: "Sugar-Free", comps: ["BACCHUSE Sugar Free"] },
  { cmfb: "Wurkz Ice", cat: "Menthol / Ice", comps: ["Champion", "King Kong Ice", "Krud Ice"] },
  { cmfb: "EXPREZ Melon", cat: "Exprez / Can", comps: ["Sting Can 330ml", "Idol Can 330ml"] },
  { cmfb: "EXPREZ Can", cat: "Exprez / Can", comps: ["Sting Can 330ml", "Idol Can 330ml"] },
  { cmfb: "IZE PET 300ml Flavour", cat: "CSD PET 300ml", comps: ["POP Z Flavour", "V Cola 350ml"] },
  { cmfb: "IZE COLA PET 1.5L All SKUs", cat: "CSD PET 1.5L", comps: ["Coca 1.5L", "Big Cola 3L"] },
  { cmfb: "IZE COLA 500ml", cat: "IZE Cola 500ml", comps: ["Coca 650ml"] },
  { cmfb: "CAMBODIA COLA", cat: "Cola Can", comps: ["Coca Cola 330ml"] },
  { cmfb: "CAMBODIA Sport 500ml", cat: "Sport Drink", comps: ["Pocari Sweat", "V-Active Sport"] },
  { cmfb: "CAMBODIA WATER 500ml", cat: "Water 500ml", comps: ["Vital 500mL", "Provida 500mL", "Ganzberg 500ml", "Hitech 500mL"] },
  { cmfb: "CAMBODIA WATER 1500ml", cat: "Water 1500ml", comps: ["Vital 1500mL", "Provida 1500mL", "Ganzberg 1500ml", "Hitech 1500mL"] },
];

const DEFAULT_COMP_OWN = ["WURKZ", "CB LITE", "CAMBODIA ED", "CAMBODIA WATER 500ml"];

const LEFT_TABLE_LAYOUT = [
  ["I · BEER ORIGINAL", [["CBC 4.4", "Own"], ["CB Original", "Own"], ["GB Original", "Competitor"]]],
  ["II · BEER LITE", [["CB LITE", "Own"], ["GB SNOW", "Competitor"], ["HANUMAN LITE", "Competitor"], ["Krud LITE", "Competitor"], ["Greet LITE", "Competitor"]]],
  ["III · BEER BLACK", [["CB BLACK", "Own"], ["Hanuman Black", "Competitor"]]],
  ["IV · ENERGY DRINK", [["WURKZ", "Own"], ["CAMBODIA ED", "Own"], ["Boostrong", "Competitor"], ["Super Boostrong", "Competitor"], ["King Kong", "Competitor"], ["Krud ED", "Competitor"], ["AIRA", "Competitor"], ["DAZZ", "Own"], ["BACCHUSE", "Competitor"], ["Dragon", "Competitor"]]],
  ["V · SUGAR-FREE ENERGY", [["DAZZ Zero Sugar", "Own"], ["BACCHUSE Sugar Free", "Competitor"]]],
  ["VI · MENTHOL / ICE", [["Wurkz Ice", "Own"], ["Champion", "Competitor"], ["King Kong Ice", "Competitor"], ["Krud Ice", "Competitor"]]],
  ["VII · EXPREZ / CAN DRINKS", [["EXPREZ Melon", "Own"], ["EXPREZ Can", "Own"], ["Sting Can 330ml", "Competitor"], ["Idol Can 330ml", "Competitor"]]],
];

const RIGHT_TABLE_LAYOUT = [
  ["VIII · CSD PET — 300ml", [["IZE PET 300ml Flavour", "Own"], ["POP Z Flavour", "Competitor"], ["V Cola 350ml", "Competitor"]]],
  ["IX · CSD PET — 1.5L", [["IZE COLA PET 1.5L All SKUs", "Own"], ["Coca 1.5L", "Competitor"], ["Big Cola 3L", "Competitor"]]],
  ["X · IZE COLA PET — 500ml", [["IZE COLA 500ml", "Own"], ["Coca 650ml", "Competitor"]]],
  ["XI · Cambodia COLA CAN", [["CAMBODIA COLA", "Own"], ["Coca Cola 330ml", "Competitor"]]],
  ["XII · SPORT DRINK", [["CAMBODIA Sport 500ml", "Own"], ["Pocari Sweat", "Competitor"], ["V-Active Sport", "Competitor"]]],
  ["XIII · WATER 500ml", [["CAMBODIA WATER 500ml", "Own"], ["Vital 500mL", "Competitor"], ["Provida 500mL", "Competitor"], ["Ganzberg 500ml", "Competitor"], ["Hitech 500mL", "Competitor"]]],
  ["XIV · WATER 1500ml", [["CAMBODIA WATER 1500ml", "Own"], ["Vital 1500mL", "Competitor"], ["Provida 1500mL", "Competitor"], ["Ganzberg 1500ml", "Competitor"], ["Hitech 1500mL", "Competitor"]]],
  ["XV · NCP — OUTLET STOCK", [["CB LITE NCP", "Own"], ["WURKZ NCP", "Own"], ["DAZZ NCP", "Own"], ["EXPREZ Can NCP", "Own"], ["IZE COLA 500ml NCP", "Own"]]],
];

const DONT_RULES = [
  "1. មិនត្រូវលក់ផលិតផលហួសកាលបរិច្ឆេទ (Expired / Near-Expiry)",
  "2. មិនត្រូវទុកឲ្យម៉ូយដាច់ស្តុកផលិតផលសំខាន់ៗ (OOS)",
  "3. មិនត្រូវលក់បង្ខូចតម្លៃទីផ្សារ ឬលក់ខុសតំបន់",
  "4. មិនត្រូវបញ្ចូលរបាយការណ៍មិនពិត ឬមិនចុះជួបម៉ូយផ្ទាល់",
];

const NO_COMPROMISE_RULES = [
  "1. Mass Products មិនត្រូវឲ្យខ្វះស្តុកក្នុងផ្ទះម៉ូយ (CBL/Wurkz/Exprez/Dazz/Water/Sport PET 500ml/Ize PET 500ml)",
  "2. ផលិតផលហួសដឺឡេ",
  "3. ការបញ្ចូលរបាយការណ៍លក់មិនត្រឹមត្រូវ",
  "4. របាយការណ៍លក់ជូនអតិថិជនមិនពិត (ទាំងចំនួនលក់ និងតម្លៃ)។",
];

function resolveWeeklyDontBlock(isoDate) {
  const parts = String(isoDate || "2026-11-28").slice(0, 10).split("-").map(Number);
  const repMs = Date.UTC(parts[0] || 2026, (parts[1] || 11) - 1, parts[2] || 28);
  const baseMs = Date.UTC(2026, 10, 28);
  const weekIdx = Math.floor((repMs - baseMs) / (7 * 86400000));
  const isDont = ((weekIdx % 2) + 2) % 2 === 0;
  return {
    dontTitle: isDont ? "Don't" : "No Compromise",
    dontRules: isDont ? DONT_RULES : NO_COMPROMISE_RULES,
  };
}

function cleanNoteSentence(line, idx) {
  let s = String(line || "").replace(/\s+/g, " ").trim();
  s = s.replace(/^(\d+\s*[.)\-]\s*)+/, "").trim();
  if (!s || s === "—" || s.startsWith("— No ")) return s || "—";
  return `${idx + 1}. ${s}`;
}

function buildDealerReport(baseObj, regionDealer = "ALL", override = {}) {
  const reports = (baseObj && baseObj.reports) || {};
  const rec = reports[regionDealer] || reports.ALL || {};
  const totalOutlets = Number(rec.tot || 0);
  const reportDate = String(rec.dt || "2026-11-28");
  const location = (override && override.location) || String(rec.loc || "All Cambodia");
  const moveOverrides = (override && override.move_overrides) || {};
  const skuMap = rec.c || {};
  const bArr = Array.isArray(rec.b) ? rec.b : [0, 0, 0, 0];

  const buildRows = (layout) => {
    const out = [];
    for (const [secTitle, skus] of layout) {
      out.push({ type: "section", title: secTitle });
      for (const [lbl, ownership] of skus) {
        const vals = skuMap[lbl] || [0, 0, 0, 0, null, "—", "—"];
        const c1 = Number(vals[0] || 0);
        const c2 = Number(vals[1] || 0);
        const c3 = Number(vals[2] || 0);
        const c4 = Number(vals[3] || 0);
        const avail = c1 + c2 + c3 + c4;
        const pct = totalOutlets > 0 ? avail / totalOutlets : 0;
        const baseMove = vals.length > 4 ? vals[4] : null;
        const move = Object.prototype.hasOwnProperty.call(moveOverrides, lbl) ? moveOverrides[lbl] : baseMove;
        const bbe = vals.length > 5 && vals[5] ? String(vals[5]) : "—";
        const ncp = vals.length > 6 && vals[6] !== null && vals[6] !== "" ? vals[6] : "—";
        out.push({ type: "sku", label: lbl, ownership, bbe, c1, c2, c3, c4, avail, pct, move, ncp });
      }
    }
    return out;
  };

  const leftRows = buildRows(LEFT_TABLE_LAYOUT);
  const rightRows = buildRows(RIGHT_TABLE_LAYOUT);
  const allSkus = [...leftRows, ...rightRows].filter(r => r.type === "sku");

  const findSku = (lbl) => {
    const low = String(lbl || "").toLowerCase();
    return allSkus.find(r => {
      const rl = r.label.toLowerCase();
      return rl === low || (low === "ize cola pet 1.5l" && rl === "ize cola pet 1.5l all skus");
    }) || { label: lbl, move: null, avail: 0 };
  };

  const ownList = Array.isArray(override?.comparison_own_products) && override.comparison_own_products.length
    ? override.comparison_own_products
    : DEFAULT_COMP_OWN;

  const comparisons = ownList.map(ownName => {
    const prod = CMFB_OWN_PRODUCTS.find(p => p.cmfb.toLowerCase() === String(ownName).toLowerCase());
    const ownR = findSku(ownName);
    const cands = prod ? prod.comps : ["GB SNOW"];
    let best = { label: cands[0], move: null, avail: 0 };
    for (const cn of cands) {
      const cr = findSku(cn);
      if (cr.move !== null && (best.move === null || cr.move > best.move || (cr.move === best.move && cr.avail > best.avail))) {
        best = cr;
      }
    }
    return { own: ownName, ownMove: ownR.move, comp: best.label, compMove: best.move, win: Number(best.avail || 0) };
  });

  const rawIss = Array.isArray(override?.issues) ? override.issues : (rec.iss || []);
  const rawSug = Array.isArray(override?.suggestions) ? override.suggestions : (rec.sug || []);
  const issues = rawIss.filter(Boolean).map((l, i) => cleanNoteSentence(l, i));
  const suggestions = rawSug.filter(Boolean).map((l, i) => cleanNoteSentence(l, i));
  const weekly = resolveWeeklyDontBlock(reportDate);

  return {
    regionDealer,
    reportDate,
    reportType: "GT",
    group: rec.grp || 2,
    members: rec.mem || 6,
    location,
    totalOutlets,
    outletTypes: {
      Wholesale: Number(bArr[0] || 0),
      "Drink Shop": Number(bArr[1] || 0),
      "Wet Market": Number(bArr[2] || 0),
      Trolley: Number(bArr[3] || 0),
    },
    leftRows,
    rightRows,
    comparisons,
    dontTitle: weekly.dontTitle,
    dontRules: weekly.dontRules,
    issues: issues.length ? issues : ["—"],
    suggestions: suggestions.length ? suggestions : ["—"],
  };
}

function guessContentType(key) {
  if (key.endsWith(".js") || key.endsWith(".mjs")) return "application/javascript; charset=utf-8";
  if (key.endsWith(".css")) return "text/css; charset=utf-8";
  if (key.endsWith(".html")) return "text/html; charset=utf-8";
  if (key.endsWith(".json")) return "application/json; charset=utf-8";
  if (key.endsWith(".svg")) return "image/svg+xml";
  if (key.endsWith(".png")) return "image/png";
  if (key.endsWith(".ico")) return "image/x-icon";
  if (key.endsWith(".woff2")) return "font/woff2";
  if (key.endsWith(".txt")) return "text/plain; charset=utf-8";
  return "application/octet-stream";
}

async function sendTelegramMessage(botToken, chatId, text, replyMarkup = null, threadId = null) {
  if (!botToken || !chatId) return null;
  const payload = {
    chat_id: chatId,
    text,
    parse_mode: "HTML",
    disable_web_page_preview: true,
  };
  if (replyMarkup) payload.reply_markup = replyMarkup;
  if (threadId) payload.message_thread_id = threadId;
  try {
    const r = await fetch(`https://api.telegram.org/bot${botToken}/sendMessage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return await r.json();
  } catch (err) {
    console.error(JSON.stringify({ event: "tg_send_error", message: err?.message || String(err) }));
    return null;
  }
}

async function pinTelegramMessage(botToken, chatId, messageId) {
  if (!botToken || !chatId || !messageId) return;
  try {
    await fetch(`https://api.telegram.org/bot${botToken}/pinChatMessage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chat_id: chatId, message_id: messageId, disable_notification: false }),
    });
  } catch (err) {
    console.error(JSON.stringify({ event: "tg_pin_error", message: err?.message || String(err) }));
  }
}

function jsonResponse(data, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type, X-Telegram-Init-Data, X-Telegram-User-Id",
      ...extraHeaders,
    },
  });
}

async function verifyTelegramInitData(initData, botToken) {
  if (!initData) return null;
  try {
    const params = new URLSearchParams(initData);
    const userRaw = params.get("user");
    const hash = params.get("hash");
    const user = userRaw ? JSON.parse(userRaw) : null;

    if (botToken && hash) {
      const pairs = [];
      for (const [k, v] of params.entries()) {
        if (k !== "hash") pairs.push(`${k}=${v}`);
      }
      pairs.sort();
      const dataCheckString = pairs.join(String.fromCharCode(10));
      const enc = new TextEncoder();
      const secretKey = await crypto.subtle.importKey(
        "raw",
        enc.encode("WebAppData"),
        { name: "HMAC", hash: "SHA-256" },
        false,
        ["sign"]
      );
      const secretBuf = await crypto.subtle.sign("HMAC", secretKey, enc.encode(botToken));
      const checkKey = await crypto.subtle.importKey(
        "raw",
        secretBuf,
        { name: "HMAC", hash: "SHA-256" },
        false,
        ["sign"]
      );
      const sigBuf = await crypto.subtle.sign("HMAC", checkKey, enc.encode(dataCheckString));
      const hex = [...new Uint8Array(sigBuf)].map(b => b.toString(16).padStart(2, "0")).join("");
      if (hex !== hash) return null;
    }
    return user;
  } catch (_) {
    return null;
  }
}

async function d1RunWithRetry(stmt, maxAttempts = 3) {
  let lastErr = null;
  for (let i = 0; i < maxAttempts; i++) {
    try {
      return await stmt.run();
    } catch (err) {
      lastErr = err;
      const msg = String(err?.message || "");
      if (i < maxAttempts - 1 && (msg.includes("busy") || msg.includes("locked") || msg.includes("overloaded") || msg.includes("timeout"))) {
        await new Promise(r => setTimeout(r, 80 * (i + 1) + Math.floor(Math.random() * 60)));
        continue;
      }
      throw err;
    }
  }
  throw lastErr;
}

async function resolveCaller(request, env) {
  const initData = request.headers.get("X-Telegram-Init-Data") || "";
  if (initData) {
    const tgUser = await verifyTelegramInitData(initData, env.TELEGRAM_BOT_TOKEN || "");
    if (tgUser && tgUser.id) {
      const uid = Number(tgUser.id);
      return {
        userId: uid,
        username: tgUser.username || "",
        fullName: [tgUser.first_name, tgUser.last_name].filter(Boolean).join(" "),
        isAdmin: ADMIN_TELEGRAM_IDS.has(uid),
        source: "telegram_webapp",
      };
    }
  }
  const hdrUid = Number(request.headers.get("X-Telegram-User-Id") || 0);
  const urlUid = Number(new URL(request.url).searchParams.get("admin_id") || 0);
  const uid = hdrUid || urlUid || 0;
  return {
    userId: uid,
    username: "",
    fullName: "",
    isAdmin: ADMIN_TELEGRAM_IDS.has(uid),
    source: uid ? "header" : "anonymous",
  };
}

function normalizeOutletType(v) {
  const s = String(v || "").trim().toLowerCase();
  if (s.includes("wholesale") || s === "wholesale") return "Wholesale";
  if (s.includes("wet") || s === "wet_market") return "Wet Market";
  if (s.includes("trolley") || s === "trolley") return "Trolley";
  return "Drink Shop";
}

function outletTypeIdx(label) {
  if (label === "Wholesale") return 0;
  if (label === "Wet Market") return 2;
  if (label === "Trolley") return 3;
  return 1;
}

function parsePresentationSchedule(text) {
  const s = String(text || "");
  if (!/schedule\s+presentation/i.test(s)) return null;
  // Parse date: DD-MM-YYYY or YYYY-MM-DD
  let isoDate = new Date().toISOString().slice(0, 10);
  const mDmy = s.match(/(\d{1,2})[-/](\d{1,2})[-/](\d{4})/);
  const mYmd = s.match(/(\d{4})[-/](\d{1,2})[-/](\d{1,2})/);
  if (mYmd) {
    isoDate = `${mYmd[1]}-${mYmd[2].padStart(2, "0")}-${mYmd[3].padStart(2, "0")}`;
  } else if (mDmy) {
    isoDate = `${mDmy[3]}-${mDmy[2].padStart(2, "0")}-${mDmy[1].padStart(2, "0")}`;
  }
  // Extract numbered dealers like "1/ CA8", "2/ PKB4", "6. RTK4"
  const dealers = [];
  const re = /^\s*\d+\s*[/.)]\s*([A-Za-z0-9_-]+)/gm;
  let m;
  while ((m = re.exec(s)) !== null) {
    const code = m[1].trim().toUpperCase();
    if (code && !dealers.includes(code)) dealers.push(code);
  }
  if (!dealers.length) return null;
  return { scheduleDate: isoDate, dealers, rawText: s };
}

async function runMissingSummaryAlerts(env, targetDate = null) {
  const sched = targetDate
    ? await env.DB.prepare("SELECT * FROM presentation_schedules WHERE schedule_date = ?").bind(targetDate).first()
    : await env.DB.prepare("SELECT * FROM presentation_schedules ORDER BY schedule_date DESC LIMIT 1").first();
  if (!sched) return { ok: false, reason: "No presentation schedule saved yet." };

  const dealers = JSON.parse(sched.dealers_json || "[]");
  const dateStr = sched.schedule_date;
  const ready = [];
  const missing = [];
  const alertedUsers = new Set();

  for (const dCode of dealers) {
    const rows = await env.DB.prepare(
      "SELECT DISTINCT telegram_user_id, telegram_username, key_issues, suggestions FROM submissions WHERE report_date = ? AND UPPER(dealer) = ?"
    ).bind(dateStr, dCode).all();
    const list = rows.results || [];
    const hasIssues = list.some(r => String(r.key_issues || "").trim().length > 0);
    const hasSugg = list.some(r => String(r.suggestions || "").trim().length > 0);

    if (hasIssues && hasSugg) {
      ready.push({ dealer: dCode, count: list.length });
    } else {
      const uids = [...new Set(list.map(r => Number(r.telegram_user_id || 0)).filter(id => id > 0 && !ADMIN_TELEGRAM_IDS.has(id)))];
      missing.push({ dealer: dCode, hasIssues, hasSugg, userIds: uids });
      // Send direct bilingual Khmer + English reminder to every user who submitted for this dealer today!
      const missingParts = [!hasIssues ? "បញ្ហាទីផ្សារ (Key Issues)" : null, !hasSugg ? "បញ្ហាត្រូវដោះស្រាយ (Suggestions)" : null].filter(Boolean).join(" & ");
      const userAlert =
        `⚠️ <b>Missing Summary Alert — ${dCode} (${dateStr})</b>\n\n` +
        `សួស្តីក្រុមការងារ <b>${dCode}</b>! ថ្ងៃនេះដេប៉ូ <b>${dCode}</b> មានឈ្មោះក្នុង <b>Schedule Presentation</b> ពេលរសៀល។\n` +
        `ម៉ោង <b>11:00 AM</b> ហើយ ប៉ុន្តែមិនទាន់ឃើញបញ្ចូល៖\n` +
        `• ❌ <b>${missingParts}</b>\n\n` +
        `សូមមេត្តាចូលបំពេញ Summary ជាបន្ទាន់តាម Mini App ខាងក្រោម៖`;
      for (const uid of uids) {
        alertedUsers.add(uid);
        await sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, uid, userAlert, {
          inline_keyboard: [[{ text: "📋 Fill Missing Summary Now", web_app: { url: MINI_APP_URL } }]],
        });
      }
    }
  }

  // Send consolidated 11:00 AM Summary Status Report to Admin (5400514256)
  const adminMsg =
    `⏰ <b>11:00 AM Presentation Summary Check (${dateStr})</b>\n` +
    `Scheduled Dealers: <b>${dealers.length}</b> (${dealers.join(", ")})\n\n` +
    `✅ <b>Ready (${ready.length}):</b> ${ready.length ? ready.map(r => r.dealer).join(", ") : "None"}\n` +
    `🔴 <b>Missing Summary (${missing.length}):</b>\n` +
    (missing.length
      ? missing.map((m, i) => `${i + 1}. <b>${m.dealer}</b> — Missing: ${[!m.hasIssues ? "បញ្ហាទីផ្សារ" : null, !m.hasSugg ? "បញ្ហាត្រូវដោះស្រាយ" : null].filter(Boolean).join(", ")} (Alerted ${m.userIds.length} user${m.userIds.length === 1 ? "" : "s"})`).join("\n")
      : "🎉 All scheduled dealers completed their Summary!");

  await sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, 5400514256, adminMsg, {
    inline_keyboard: [[{ text: "📊 Open Admin Report", web_app: { url: MINI_APP_URL } }]],
  });
  await env.DB.prepare("UPDATE presentation_schedules SET alert_sent_at = datetime('now') WHERE schedule_date = ?").bind(dateStr).run();
  return { ok: true, date: dateStr, ready: ready.length, missing: missing.length, alertedUsers: alertedUsers.size };
}

export default {
  async scheduled(event, env, ctx) {
    // Runs at 04:00 UTC = 11:00 AM Asia/Phnom_Penh every Saturday (cron: "0 4 * * 6")
    ctx.waitUntil(runMissingSummaryAlerts(env));
  },

  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname;

    if (request.method === "OPTIONS") {
      return jsonResponse({ ok: true }, 204);
    }

    try {
      // 0. Telegram Bot Webhook (replaces ngrok / Railway polling 100% on Cloudflare Edge!)
      if (path === "/api/telegram/webhook" && request.method === "POST") {
        const update = await request.json().catch(() => ({}));
        const msg = update.message || update.edited_message;
        if (msg && msg.chat && msg.chat.id) {
          const chatId = msg.chat.id;
          const fromId = Number(msg.from?.id || 0);
          const isAdmin = ADMIN_TELEGRAM_IDS.has(fromId);
          const txt = String(msg.text || "").trim();
          const cmd = txt.split(/\s+/)[0].toLowerCase().split("@")[0];

          const parsedSched = isAdmin ? parsePresentationSchedule(txt) : null;
          if (parsedSched) {
            await env.DB.prepare(
              "INSERT OR REPLACE INTO presentation_schedules (schedule_date, raw_text, dealers_json, alert_sent_at, created_by) VALUES (?, ?, ?, '', ?)"
            ).bind(parsedSched.scheduleDate, parsedSched.rawText, JSON.stringify(parsedSched.dealers), fromId).run();
            const confirmMsg =
              `📅 <b>Presentation Schedule Saved (${parsedSched.scheduleDate})</b>\n` +
              `Dealers (${parsedSched.dealers.length}): <b>${parsedSched.dealers.join(", ")}</b>\n\n` +
              `⏰ Automatic Missing-Summary Alert is armed for <b>11:00 AM</b> (checking បញ្ហាទីផ្សារ & បញ្ហាត្រូវដោះស្រាយ).\n` +
              `Send /check_summary anytime to run a check immediately.`;
            ctx.waitUntil(sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, confirmMsg));
          } else if (cmd === "/pin" || cmd === "/share") {
            const threadId = msg.message_thread_id || null;
            const cardText = `📋 <b>CMFB Market Survey</b>\nTap the button below to open the survey form.`;
            const kb = { inline_keyboard: [[{ text: "📋 Open Market Survey", url: DIRECT_MINI_APP_LINK }]] };
            ctx.waitUntil((async () => {
              const sent = await sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, cardText, kb, threadId);
              if (cmd === "/pin" && sent && sent.ok && sent.result && sent.result.message_id) {
                await pinTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, sent.result.message_id);
              }
            })());
          } else if (cmd === "/check_summary" && isAdmin) {
            ctx.waitUntil(runMissingSummaryAlerts(env));
          } else if (cmd === "/stats" && isAdmin) {
            const totRow = await env.DB.prepare("SELECT COUNT(*) AS cnt, MAX(report_date) AS latest FROM submissions").first();
            const topDealers = await env.DB.prepare(
              "SELECT region || '-' || dealer AS rd, COUNT(*) AS cnt FROM submissions WHERE report_date = ? GROUP BY region, dealer ORDER BY cnt DESC LIMIT 6"
            ).bind(totRow?.latest || "2026-11-28").all();
            const lines = (topDealers.results || []).map((r, i) => `${i + 1}. <b>${r.rd}</b>: ${r.cnt} outlets`).join("\n");
            const summary =
              `📊 <b>CMFB Market Survey — Cloudflare D1 Live Stats</b>\n` +
              `• Total GT Submissions: <b>${totRow?.cnt || 0}</b>\n` +
              `• Latest Survey Date: <b>${totRow?.latest || "—"}</b>\n\n` +
              `<b>Top Active Dealers (${totRow?.latest || "latest"}):</b>\n${lines || "No rows yet"}`;
            ctx.waitUntil(sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, summary, {
              inline_keyboard: [[{ text: "📊 Open Admin Report & Map", web_app: { url: MINI_APP_URL } }]],
            }));
          } else if (cmd === "/start" || cmd === "/survey" || cmd === "/menu" || cmd === "/help") {
            const greeting = isAdmin
              ? `🛡️ <b>CMFB Market Survey — Admin Access (ID: ${fromId})</b>\n\nYou have full access to:\n• ⊕ New Survey\n• 🕒 Submission History\n• 📊 Generate Report (Sheet 1 + Map)\n• 🗺️ Map Dashboard\n\nTap below to launch:`
              : `📋 <b>CMFB Market Survey (General Trade)</b>\n\nសូមចុចប៊ូតុងខាងក្រោមដើម្បីបើកទម្រង់ស្ទង់មតិ (New Survey) និងមើលប្រវត្តិ (Submission History)៖`;
            const btnLabel = isAdmin ? "🛡️ Open CMFB Admin Platform" : "📋 Open CMFB Market Survey";
            ctx.waitUntil(sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, greeting, {
              inline_keyboard: [[{ text: btnLabel, web_app: { url: MINI_APP_URL } }]],
            }));
          }
        }
        return jsonResponse({ ok: true });
      }

      // 1. Health Check
      if (path === "/api/health" && request.method === "GET") {
        const cntRow = await env.DB.prepare("SELECT COUNT(*) AS cnt, MAX(report_date) AS latest_date FROM submissions").first();
        return jsonResponse({
          status: "ok",
          platform: "Cloudflare Workers + D1",
          totalSubmissions: Number(cntRow?.cnt || 0),
          latestDate: cntRow?.latest_date || null,
          timestamp: new Date().toISOString(),
        });
      }

      const caller = await resolveCaller(request, env);

      // 2. Identity & Role Check
      if (path === "/api/me" && request.method === "GET") {
        return jsonResponse({
          userId: caller.userId,
          username: caller.username || null,
          fullName: caller.fullName || null,
          isAdmin: caller.isAdmin,
          role: caller.isAdmin ? "admin" : "field",
          allowedTabs: caller.isAdmin ? ["report", "map", "summary"] : ["new", "history"],
        });
      }

      // 2b. V2 Executive Report & Compliance APIs (Next.js Shadcn UI Frontend on Cloudflare Edge)
      if (path === "/api/reports/catalog" && request.method === "GET") {
        const baseRaw = await env.ASSETS_KV.get("survey_2026_11_28.json");
        const baseObj = baseRaw ? JSON.parse(baseRaw) : { meta: {}, dealers: [] };
        return jsonResponse({
          ownProducts: CMFB_OWN_PRODUCTS,
          ncpItems: NCP_STOCK_ITEMS,
          dealers: baseObj.dealers || [],
          meta: baseObj.meta || {},
        });
      }

      if (path === "/api/reports/summary" && request.method === "GET") {
        const dealer = url.searchParams.get("dealer") || "ALL";
        const [baseRaw, ovRaw] = await Promise.all([
          env.ASSETS_KV.get("survey_2026_11_28.json"),
          env.ASSETS_KV.get(`override:${dealer}`),
        ]);
        const baseObj = baseRaw ? JSON.parse(baseRaw) : { reports: {} };
        const override = ovRaw ? JSON.parse(ovRaw) : {};
        return jsonResponse(buildDealerReport(baseObj, dealer, override));
      }

      const ovResetMatch = path.match(/^\/api\/reports\/overrides\/([^/]+)\/moves$/);
      if (ovResetMatch && request.method === "DELETE") {
        const dealer = decodeURIComponent(ovResetMatch[1]);
        const [baseRaw, ovRaw] = await Promise.all([
          env.ASSETS_KV.get("survey_2026_11_28.json"),
          env.ASSETS_KV.get(`override:${dealer}`),
        ]);
        const baseObj = baseRaw ? JSON.parse(baseRaw) : { reports: {} };
        const existing = ovRaw ? JSON.parse(ovRaw) : {};
        delete existing.move_overrides;
        await env.ASSETS_KV.put(`override:${dealer}`, JSON.stringify(existing));
        return jsonResponse({ ok: true, report: buildDealerReport(baseObj, dealer, existing) });
      }

      const ovMatch = path.match(/^\/api\/reports\/overrides\/([^/]+)$/);
      if (ovMatch && request.method === "PUT") {
        const dealer = decodeURIComponent(ovMatch[1]);
        const body = await request.json().catch(() => ({}));
        const [baseRaw, ovRaw] = await Promise.all([
          env.ASSETS_KV.get("survey_2026_11_28.json"),
          env.ASSETS_KV.get(`override:${dealer}`),
        ]);
        const baseObj = baseRaw ? JSON.parse(baseRaw) : { reports: {} };
        const existing = ovRaw ? JSON.parse(ovRaw) : {};
        const merged = {
          ...existing,
          ...body,
          move_overrides: body.move_overrides
            ? { ...(existing.move_overrides || {}), ...body.move_overrides }
            : existing.move_overrides,
          updated_at: new Date().toISOString(),
        };
        await env.ASSETS_KV.put(`override:${dealer}`, JSON.stringify(merged));
        return jsonResponse({ ok: true, report: buildDealerReport(baseObj, dealer, merged) });
      }

      if (path === "/api/reports/compliance" && request.method === "GET") {
        const regFilter = url.searchParams.get("region") || "ALL";
        const stFilter = url.searchParams.get("status") || "ALL";
        const q = (url.searchParams.get("q") || "").trim().toLowerCase();
        const baseRaw = await env.ASSETS_KV.get("survey_2026_11_28.json");
        const baseObj = baseRaw ? JSON.parse(baseRaw) : { reports: {} };
        const reports = baseObj.reports || {};
        const allRows = [];
        for (const [rd, rec] of Object.entries(reports)) {
          if (rd === "ALL") continue;
          const [region, dealer] = rd.includes("-") ? rd.split("-", 2) : ["R1", rd];
          const iss = (rec.iss || []).filter(x => x && x !== "—" && !String(x).startsWith("— No "));
          const sug = (rec.sug || []).filter(x => x && x !== "—" && !String(x).startsWith("— No "));
          const hasIssues = iss.length > 0;
          const hasSuggestions = sug.length > 0;
          const status = (hasIssues && hasSuggestions) ? "COMPLETED" : ((hasIssues || hasSuggestions) ? "PARTIAL" : "MISSING");
          allRows.push({
            regionDealer: rd, region, dealer,
            date: String(rec.dt || "2026-11-28"),
            outlets: Number(rec.tot || 0),
            issuesCount: iss.length,
            suggestionsCount: sug.length,
            hasIssues, hasSuggestions, status,
          });
        }
        allRows.sort((a, b) => a.regionDealer.localeCompare(b.regionDealer));
        const total = allRows.length;
        const completed = allRows.filter(r => r.status === "COMPLETED").length;
        const partial = allRows.filter(r => r.status === "PARTIAL").length;
        const missing = allRows.filter(r => r.status === "MISSING").length;
        const filtered = allRows.filter(r => {
          if (regFilter !== "ALL" && r.region !== regFilter) return false;
          if (stFilter !== "ALL" && r.status !== stFilter) return false;
          if (q && !r.regionDealer.toLowerCase().includes(q) && !r.dealer.toLowerCase().includes(q)) return false;
          return true;
        });
        return jsonResponse({
          kpi: { total, completed, partial, missing, completionRate: total ? Math.round((completed / total) * 100) : 0 },
          items: filtered,
        });
      }

      if (path === "/api/reports/export/excel" && request.method === "GET") {
        const dealer = url.searchParams.get("dealer") || "ALL";
        const [baseRaw, ovRaw] = await Promise.all([
          env.ASSETS_KV.get("survey_2026_11_28.json"),
          env.ASSETS_KV.get(`override:${dealer}`),
        ]);
        const baseObj = baseRaw ? JSON.parse(baseRaw) : { reports: {} };
        const override = ovRaw ? JSON.parse(ovRaw) : {};
        const rep = buildDealerReport(baseObj, dealer, override);
        const esc = v => `"${String(v ?? "").replace(/"/g, '""')}"`;
        const lines = [
          ["CMFB Market Improvement Report", rep.regionDealer, rep.location, rep.reportDate].map(esc).join(","),
          ["Total Outlets", rep.totalOutlets, "Report Type", rep.reportType].map(esc).join(","),
          "",
          ["Product", "Ownership", "BBE", "WS", "Drink", "Wet", "Trol.", "Avail", "Availability %", "Move /10", "NCP"].map(esc).join(","),
          ...[...rep.leftRows, ...rep.rightRows].filter(r => r.type === "sku").map(r =>
            [r.label, r.ownership, r.bbe, r.c1, r.c2, r.c3, r.c4, r.avail, `${Math.round(r.pct * 100)}%`, r.move ?? "—", r.ncp].map(esc).join(",")
          ),
          "",
          [rep.dontTitle].map(esc).join(","),
          ...rep.dontRules.map(l => esc(l)),
          "",
          ["បញ្ហាទីផ្សារ"].map(esc).join(","),
          ...rep.issues.map(l => esc(l)),
          "",
          ["បញ្ហាត្រូវដោះស្រាយ"].map(esc).join(","),
          ...rep.suggestions.map(l => esc(l)),
        ];
        return new Response("\uFEFF" + lines.join("\r\n"), {
          headers: {
            "Content-Type": "text/csv; charset=utf-8",
            "Content-Disposition": `attachment; filename="CMFB_Market_Report_${dealer}_${rep.reportDate}.csv"`,
            "Access-Control-Allow-Origin": "*",
          },
        });
      }

      if (path === "/api/map/outlets" && request.method === "GET") {
        const dealer = (url.searchParams.get("dealer") || "ALL").toUpperCase();
        const baseRaw = await env.ASSETS_KV.get("survey_2026_11_28.json");
        const baseObj = baseRaw ? JSON.parse(baseRaw) : { meta: {}, outlets: [] };
        let outlets = baseObj.outlets || [];
        if (dealer && dealer !== "ALL") {
          outlets = outlets.filter(o => String(o.rd || "").toUpperCase() === dealer || String(o.d || "").toUpperCase() === dealer);
        }
        return jsonResponse({ meta: baseObj.meta || {}, total: outlets.length, outlets });
      }

      // 3. Static KML Geo Assets from KV (Admin-only, edge-cached)
      if (path === "/api/geo/territories" && request.method === "GET") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const raw = await env.ASSETS_KV.get("kml_territories.json");
        if (!raw) return jsonResponse({ error: "Territories asset not uploaded" }, 404);
        return new Response(raw, {
          headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "public, max-age=86400",
            "Access-Control-Allow-Origin": "*",
          },
        });
      }

      if (path === "/api/geo/communes" && request.method === "GET") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const raw = await env.ASSETS_KV.get("kml_communes.json");
        if (!raw) return jsonResponse({ error: "Communes asset not uploaded" }, 404);
        return new Response(raw, {
          headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "public, max-age=86400",
            "Access-Control-Allow-Origin": "*",
          },
        });
      }

      // 4. Admin-only: Precomputed + Live Survey Data Bundle (for Map & Sheet 1 Summary Report)
      if (path === "/api/admin/survey-bundle" && request.method === "GET") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const requestedDate = url.searchParams.get("date") || "";

        // Fetch baseline 2026-11-28 bundle from KV if present, and merge any newer D1 submissions!
        const baseRaw = await env.ASSETS_KV.get("survey_2026_11_28.json");
        const baseObj = baseRaw ? JSON.parse(baseRaw) : { meta: {}, dealers: [], outlets: [], reports: {} };

        // Query live submissions created via the Telegram Mini App (not seed rows)
        const liveRes = await env.DB.prepare(
          `SELECT id, report_date, region, dealer, group_no, member_no, outlet_name, outlet_type,
                  location_text, lat, lon, province, district, commune, commune_key,
                  key_issues, suggestions, payload_json, map_scores_json, created_at
           FROM submissions
           WHERE id NOT LIKE 'S28-%'
           ${requestedDate ? "AND report_date = ?" : ""}
           ORDER BY created_at DESC LIMIT 1000`
        ).bind(...(requestedDate ? [requestedDate] : [])).all();

        const liveRows = liveRes.results || [];
        const datesRes = await env.DB.prepare(
          "SELECT report_date, COUNT(*) AS cnt FROM submissions GROUP BY report_date ORDER BY report_date DESC LIMIT 30"
        ).all();

        return jsonResponse({
          base: baseObj,
          liveCount: liveRows.length,
          liveRows,
          dates: datesRes.results || [],
        });
      }

      // 4b. Admin-only (5400514256): Upload static KV asset (supports nested Next.js _next/* paths!)
      const kvPutMatch = path.match(/^\/api\/admin\/kv\/(.+)$/);
      if (kvPutMatch && request.method === "PUT") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const key = decodeURIComponent(kvPutMatch[1]);
        const allowedSingle = new Set(["index.html", "kml_territories.json", "kml_communes.json", "survey_2026_11_28.json"]);
        if (!allowedSingle.has(key) && !key.startsWith("_next/")) {
          return jsonResponse({ error: "Invalid asset key" }, 400);
        }
        const buf = await request.arrayBuffer();
        await env.ASSETS_KV.put(key, buf);
        return jsonResponse({ ok: true, key, bytes: buf.byteLength });
      }

      if (path === "/api/admin/seed-batch" && request.method === "POST") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const body = await request.json();
        const rows = Array.isArray(body.rows) ? body.rows : [];
        if (!rows.length) return jsonResponse({ ok: true, inserted: 0 });
        const stmt = env.DB.prepare(
          `INSERT OR REPLACE INTO submissions (
             id, report_date, region, dealer, report_type, group_no, member_no,
             outlet_name, outlet_type, is_new_outlet, phone, location_text,
             lat, lon, province, district, commune, commune_key,
             key_issues, suggestions, payload_json, map_scores_json,
             telegram_user_id, telegram_username, telegram_full_name
           ) VALUES (?, ?, ?, ?, 'GT', ?, ?, ?, ?, '', '', ?, ?, ?, ?, ?, ?, ?, '', '', '{}', ?, 5400514256, 'admin', 'Seed 2026-11-28')`
        );
        const batch = rows.map(r => stmt.bind(
          String(r.id),
          String(r.dt || "2026-11-28"),
          String(r.r || "R1"),
          String(r.d || "CA1"),
          String(r.grp || ""),
          String(r.mem || ""),
          String(r.n || "Outlet"),
          String(r.ot || "Drink Shop"),
          String(r.v || ""),
          Number(r.la) || 0,
          Number(r.lo) || 0,
          String(r.p || ""),
          String(r.di || ""),
          String(r.c || ""),
          String(r.ck || ""),
          JSON.stringify({ o: r.o || [], ci: r.ci || [], cm: r.cm || [] })
        ));
        await env.DB.batch(batch);
        return jsonResponse({ ok: true, inserted: rows.length });
      }

      // 5. Submissions CRUD (D1 Database — Replaces KoboToolbox 100%)
      if (path === "/api/submissions" && request.method === "GET") {
        const limit = Math.min(200, Math.max(1, Number(url.searchParams.get("limit") || 100)));
        const dateFilter = url.searchParams.get("date") || "";
        const dealerFilter = url.searchParams.get("dealer") || "";

        let sql = `SELECT id, report_date, region, dealer, report_type, group_no, member_no,
                          outlet_name, outlet_type, is_new_outlet, phone, location_text,
                          lat, lon, province, district, commune, commune_key,
                          key_issues, suggestions, payload_json,
                          telegram_user_id, telegram_username, telegram_full_name,
                          created_at, updated_at
                   FROM submissions WHERE 1=1`;
        const binds = [];

        if (!caller.isAdmin) {
          // Regular field users see ONLY their own submitted surveys!
          sql += " AND telegram_user_id = ?";
          binds.push(caller.userId);
        }
        if (dateFilter) {
          sql += " AND report_date = ?";
          binds.push(dateFilter);
        }
        if (dealerFilter) {
          sql += " AND dealer = ?";
          binds.push(dealerFilter.toUpperCase());
        }
        sql += " ORDER BY created_at DESC LIMIT ?";
        binds.push(limit);

        const res = await env.DB.prepare(sql).bind(...binds).all();
        const items = (res.results || []).map(row => {
          let payload = {};
          try { payload = JSON.parse(row.payload_json || "{}"); } catch (_) {}
          return {
            ...payload,
            _id: row.id,
            id: row.id,
            report_date: row.report_date,
            region: row.region,
            dealer: row.dealer,
            final_summary_report_type: "gt",
            group_no: row.group_no,
            member_no: row.member_no,
            outlet_name: row.outlet_name,
            outlet_type: payload.outlet_type || row.outlet_type.toLowerCase().replace(/\s+/g, "_"),
            outlet_type_label: row.outlet_type,
            is_new_outlet: row.is_new_outlet,
            phone_number_outlet: row.phone,
            location_of_visit_text: row.location_text,
            lat: row.lat,
            lon: row.lon,
            province: row.province,
            district: row.district,
            commune: row.commune,
            key_issues_detail: row.key_issues,
            initiative_idea_suggestion: row.suggestions,
            telegram_user_id: row.telegram_user_id,
            telegram_username: row.telegram_username,
            _submittedAt: row.created_at,
            _synced: true,
          };
        });

        return jsonResponse({ ok: true, isAdmin: caller.isAdmin, count: items.length, items });
      }

      if (path === "/api/submissions" && request.method === "POST") {
        const body = await request.json();
        const id = body._id || body.id || crypto.randomUUID();
        const reportDate = String(body.report_date || new Date().toISOString().slice(0, 10)).slice(0, 10);
        const region = String(body.region || "R1").trim().toUpperCase();
        const dealer = String(body.dealer || "CA1").trim().toUpperCase();
        const outletName = String(body.outlet_name || "").trim();
        if (!outletName) {
          return jsonResponse({ ok: false, error: "outlet_name is required" }, 400);
        }

        const outletType = normalizeOutletType(body.outlet_type);
        const lat = body.lat !== undefined && body.lat !== "" && body.lat !== null ? Number(body.lat) : null;
        const lon = body.lon !== undefined && body.lon !== "" && body.lon !== null ? Number(body.lon) : null;
        const uid = caller.userId || Number(body.telegram_user_id || 0);
        const uname = caller.username || String(body.telegram_username || "");
        const ufull = caller.fullName || String(body.telegram_full_name || "");

        await env.DB.prepare(
          `INSERT INTO submissions (
             id, report_date, region, dealer, report_type, group_no, member_no,
             outlet_name, outlet_type, is_new_outlet, phone, location_text,
             lat, lon, province, district, commune, commune_key,
             key_issues, suggestions, payload_json,
             telegram_user_id, telegram_username, telegram_full_name,
             created_at, updated_at
           ) VALUES (?, ?, ?, ?, 'GT', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
           ON CONFLICT(id) DO UPDATE SET
             report_date = excluded.report_date,
             region = excluded.region,
             dealer = excluded.dealer,
             group_no = excluded.group_no,
             member_no = excluded.member_no,
             outlet_name = excluded.outlet_name,
             outlet_type = excluded.outlet_type,
             is_new_outlet = excluded.is_new_outlet,
             phone = excluded.phone,
             location_text = excluded.location_text,
             lat = excluded.lat,
             lon = excluded.lon,
             key_issues = excluded.key_issues,
             suggestions = excluded.suggestions,
             payload_json = excluded.payload_json,
             updated_at = datetime('now')`
        ).bind(
          id,
          reportDate,
          region,
          dealer,
          String(body.group_no || ""),
          String(body.member_no || ""),
          outletName,
          outletType,
          String(body.is_new_outlet || ""),
          String(body.phone_number_outlet || ""),
          String(body.location_of_visit_text || ""),
          Number.isFinite(lat) ? lat : null,
          Number.isFinite(lon) ? lon : null,
          String(body.province || ""),
          String(body.district || ""),
          String(body.commune || ""),
          String(body.commune_key || ""),
          String(body.key_issues_detail || ""),
          String(body.initiative_idea_suggestion || ""),
          JSON.stringify(body),
          uid,
          uname,
          ufull
        ).run();

        console.log(JSON.stringify({ event: "submission_saved", id, region, dealer, outletType, uid }));
        if (env.TELEGRAM_BOT_TOKEN) {
          const alertText =
            `✅ <b>New GT Survey Submitted</b>\n` +
            `• <b>${region}-${dealer}</b> | ${outletName} (${outletType})\n` +
            `• Date: <b>${reportDate}</b>` +
            (Number.isFinite(lat) && Number.isFinite(lon) ? `\n• GPS: <code>${lat.toFixed(5)}, ${lon.toFixed(5)}</code>` : "") +
            (uname ? `\n• By: @${uname} (${uid})` : (uid ? `\n• By ID: ${uid}` : ""));
          ctx.waitUntil(sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, 5400514256, alertText));
        }
        return jsonResponse({ ok: true, id, report_date: reportDate, synced: true }, 201);
      }

      const subMatch = path.match(/^\/api\/submissions\/([^/]+)$/);
      if (subMatch && request.method === "DELETE") {
        const targetId = decodeURIComponent(subMatch[1]);
        const existing = await env.DB.prepare("SELECT telegram_user_id FROM submissions WHERE id = ?").bind(targetId).first();
        if (!existing) return jsonResponse({ ok: false, error: "Not found" }, 404);
        if (!caller.isAdmin && Number(existing.telegram_user_id) !== caller.userId) {
          return jsonResponse({ ok: false, error: "Forbidden" }, 403);
        }
        await env.DB.prepare("DELETE FROM submissions WHERE id = ?").bind(targetId).run();
        return jsonResponse({ ok: true, deleted: targetId });
      }

      // 6. Serve Next.js Static Chunks (/_next/*) & Production Frontend HTML from KV
      if (path.startsWith("/_next/")) {
        const key = path.slice(1);
        const asset = await env.ASSETS_KV.get(key, { type: "arrayBuffer" });
        if (!asset) return new Response("Asset not found", { status: 404 });
        return new Response(asset, {
          headers: {
            "Content-Type": guessContentType(key),
            "Cache-Control": "public, max-age=31536000, immutable",
          },
        });
      }

      if (path === "/" || path === "/survey" || path === "/app") {
        const html = await env.ASSETS_KV.get("index.html");
        if (!html) {
          return new Response("Frontend asset index.html is not uploaded yet.", { status: 503 });
        }
        return new Response(html, {
          headers: {
            "Content-Type": "text/html; charset=utf-8",
            "Cache-Control": "public, max-age=0, must-revalidate",
          },
        });
      }

      return jsonResponse({ error: "Not Found", path }, 404);
    } catch (err) {
      console.error(JSON.stringify({ event: "worker_error", path, message: err?.message || String(err) }));
      return jsonResponse({ ok: false, error: err?.message || "Internal Server Error" }, 500);
    }
  },
};
