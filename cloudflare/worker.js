// CMFB Market Survey — Full Production Cloudflare Worker (Frontend + REST API + D1 + KV)
// Admin Telegram ID with full platform access: 5400514256
// All other users see ONLY: New Survey + Submission History

const ADMIN_TELEGRAM_IDS = new Set([5400514256]);
const REPORT_GROUP_CHAT_ID = -1002068550887;
const MINI_APP_URL = "https://cmfb-market-survey.cmfb-survey.workers.dev";
const DIRECT_MINI_APP_LINK = "https://t.me/Mini_App_Survey_Market_Bot?startapp=survey";
const OFFICIAL_DEALERS_BY_REGION = {
  R1: ["CA1","CA2","CA3","CA4","CA5","CA6","CA7","CA8","CA9","PTM6"],
  R2: ["BTI6","CPH2","KDL1","KHT3","KRV5","KSV5","KTB1","PKB4","PMR5","SVA7","SVR4","TAK2"],
  R3: ["CUK7","KKG3","KPS7","KPT2","KSM1","KSP3","KTR4","PNP6","SRA5","TPG2"],
  R4: ["BTB1","BVL6","KCG4","KTL6","MRS5","PLN4","PUS5","VVG1"],
  R5: ["BMC2","CHK6","KRG7","KTH2","KTM8","PPR8","PPT3","PUK7","SRP1"],
  R6: ["BTY8","KCM1","MMT3","STT4","TKM2"],
  R7: ["BKE7","KRT1","KSA5","MDK2","RTK4","SNL6","STR3"],
  R8: ["AVG4","CKS1","PVH3","SMR5"],
};
const OFFICIAL_REGION_BY_DEALER = {};
for (const [_reg, _list] of Object.entries(OFFICIAL_DEALERS_BY_REGION)) {
  for (const _d of _list) OFFICIAL_REGION_BY_DEALER[_d] = _reg;
}
const OFFICIAL_DEALER_CODES = new Set(Object.keys(OFFICIAL_REGION_BY_DEALER));

function isSummaryOutletName(name) {
  const s = String(name || "").trim();
  if (!s) return false;
  const low = s.toLowerCase().replace(/\s+/g, "");
  return /សរុប|សង្ខេប|ចុងក្រោយ|បញ្ហាទីផ្សារ|បញ្ហាត្រូវដោះស្រាយ/.test(s) ||
    /(summary|overall)/.test(low);
}

function extractDealerFromTopicName(topicName) {
  const s = String(topicName || "").toUpperCase();
  const tokens = s.match(/[A-Z]{2,4}\d/g) || [];
  for (const t of tokens) {
    if (OFFICIAL_DEALER_CODES.has(t)) return t;
  }
  return "";
}

async function loadDealerTopics(env) {
  try {
    const raw = await env.ASSETS_KV.get("telegram_dealer_topics.json");
    const obj = raw ? JSON.parse(raw) : {};
    return obj && typeof obj === "object" ? obj : {};
  } catch (_) {
    return {};
  }
}

async function saveDealerTopic(env, dealer, threadId, topicName = "") {
  const d = String(dealer || "").trim().toUpperCase();
  const tid = Number(threadId || 0);
  if (!d || !tid) return null;
  const map = await loadDealerTopics(env);
  if (map[d] && Number(map[d].threadId) === tid && (!topicName || map[d].topicName === topicName)) {
    return map;
  }
  map[d] = { threadId: tid, topicName: String(topicName || map[d]?.topicName || d), updatedAt: new Date().toISOString() };
  await env.ASSETS_KV.put("telegram_dealer_topics.json", JSON.stringify(map));
  return map;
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

function getLastSaturday1500SqliteUtc(nowMs = Date.now()) {
  const KH_OFFSET = 7 * 3600 * 1000;
  // Weekly cycle: auto-clears every Friday at 09:00 AM ICT (UTC+7)
  const kh = new Date(nowMs + KH_OFFSET);
  const dow = kh.getUTCDay(); // 0=Sun..5=Fri, 6=Sat
  let daysBack = (dow + 2) % 7; // Fri->0, Sat->1..Thu->6
  if (daysBack === 0 && kh.getUTCHours() < 9) daysBack = 7;
  const cutoffUtc = new Date(Date.UTC(kh.getUTCFullYear(), kh.getUTCMonth(), kh.getUTCDate() - daysBack, 9, 0, 0) - KH_OFFSET);
  return cutoffUtc.toISOString().replace("T", " ").slice(0, 19);
}

let _geoCache = null;
async function loadGeoCache(env) {
  if (_geoCache) return _geoCache;
  try {
    const [cRaw, tRaw] = await Promise.all([
      env.ASSETS_KV.get("kml_communes.json"),
      env.ASSETS_KV.get("kml_territories.json"),
    ]);
    const comms = cRaw ? JSON.parse(cRaw) : {};
    const terr = tRaw ? JSON.parse(tRaw) : {};
    const dealerProv = {};
    if (Array.isArray(terr.dealers)) {
      for (const d of terr.dealers) {
        if (Array.isArray(d) && d[0]) {
          dealerProv[String(d[0]).toUpperCase()] = Array.isArray(d[2]) && d[2][0] ? String(d[2][0]) : "";
        }
      }
    }
    _geoCache = { scale: Number(comms._scale || 10000), comms, dealerProv };
    return _geoCache;
  } catch (_) {
    return null;
  }
}

function pointInFlatRing(px, py, ring) {
  let inside = false;
  const n = ring.length;
  for (let i = 0, j = n - 2; i < n; j = i, i += 2) {
    const xi = ring[i], yi = ring[i + 1];
    const xj = ring[j], yj = ring[j + 1];
    if (((yi > py) !== (yj > py)) && (px < ((xj - xi) * (py - yi)) / ((yj - yi) || 1e-9) + xi)) {
      inside = !inside;
    }
  }
  return inside;
}

function isFakePhnomPenhFallback(lat, lon) {
  return Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat - 11.556374) < 0.0005 && Math.abs(lon - 104.92821) < 0.0005;
}

async function resolveGeoFromLatLon(env, lat, lon, dealer, locationHint = "") {
  const dCode = String(dealer || "").trim().toUpperCase();
  const geo = await loadGeoCache(env);
  if (!geo) return { province: "", district: "", commune: "", commune_key: "", centroidLat: null, centroidLon: null };
  const fallbackProv = geo.dealerProv[dCode] || "";
  const dComms = Array.isArray(geo.comms[dCode]) ? geo.comms[dCode] : [];
  const makeRes = (c, k) => {
    let clat = null, clon = null;
    const r = c && Array.isArray(c[2]) ? c[2] : null;
    if (r && r.length >= 4) {
      let sx = 0, sy = 0, cnt = r.length / 2;
      for (let i = 0; i < r.length; i += 2) { sx += r[i]; sy += r[i + 1]; }
      clon = Number(((sx / cnt) / geo.scale).toFixed(6));
      clat = Number(((sy / cnt) / geo.scale).toFixed(6));
    }
    return {
      province: String((c && c[3]) || geo.dealerProv[k] || fallbackProv || ""),
      district: String((c && c[1]) || ""),
      commune: String((c && (c[4] || c[0])) || ""),
      commune_key: c && c[0] ? `${dCode || k}|${c[0]}` : "",
      centroidLat: clat,
      centroidLon: clon,
    };
  };

  // Reject hardcoded Phnom Penh fallback (11.556374, 104.92821) so non-Phnom-Penh dealers NEVER land in Boeng Keng Kang 1!
  const validGps = Number.isFinite(lat) && Number.isFinite(lon) && !isFakePhnomPenhFallback(lat, lon);
  if (validGps) {
    const px = lon * geo.scale, py = lat * geo.scale;
    // 1. Exact point-in-polygon inside the submitted dealer's own communes
    for (const c of dComms) {
      if (Array.isArray(c) && Array.isArray(c[2]) && pointInFlatRing(px, py, c[2])) {
        return makeRes(c, dCode);
      }
    }
    // 2. Nearest commune centroid STRICTLY inside the dealer's own territory (100% in-dealer accuracy!)
    let best = null, bestD2 = Infinity;
    for (const c of dComms) {
      const r = Array.isArray(c) && Array.isArray(c[2]) ? c[2] : null;
      if (!r || r.length < 4) continue;
      let sx = 0, sy = 0, cnt = r.length / 2;
      for (let i = 0; i < r.length; i += 2) { sx += r[i]; sy += r[i + 1]; }
      const dx = (sx / cnt) - px, dy = (sy / cnt) - py;
      const d2 = dx * dx + dy * dy;
      if (d2 < bestD2) { bestD2 = d2; best = c; }
    }
    if (best) return makeRes(best, dCode);
    // 3. Only if dealer has no KML communes at all, search all Cambodia communes
    for (const [k, list] of Object.entries(geo.comms)) {
      if (k === "_scale" || k === dCode || !Array.isArray(list)) continue;
      for (const c of list) {
        if (Array.isArray(c) && Array.isArray(c[2]) && pointInFlatRing(px, py, c[2])) {
          return makeRes(c, k);
        }
      }
    }
  }

  // 4. Text fallback when GPS is missing or fake Phnom Penh fallback: match Khmer/English commune name in locationHint inside dealer's communes
  const hint = String(locationHint || "").trim();
  if (hint && dComms.length) {
    const hintLow = hint.toLowerCase();
    for (const c of dComms) {
      const en = String(c[0] || "").trim().toLowerCase();
      const kh = String(c[4] || "").trim();
      const khShort = kh.replace(/^(ឃុំ|សង្កាត់)/, "").trim();
      if ((kh && hint.includes(kh)) || (khShort.length >= 3 && hint.includes(khShort)) || (en.length >= 4 && hintLow.includes(en))) {
        return makeRes(c, dCode);
      }
    }
  }
  // 5. Dealer centroid fallback when GPS & text both missing
  if (dComms.length) {
    let sx = 0, sy = 0, cnt = 0;
    for (const c of dComms) {
      const r = Array.isArray(c) && Array.isArray(c[2]) ? c[2] : null;
      if (!r || r.length < 4) continue;
      for (let i = 0; i < r.length; i += 2) { sx += r[i]; sy += r[i + 1]; cnt++; }
    }
    if (cnt > 0) {
      const clat = Number(((sy / cnt) / geo.scale).toFixed(6));
      const clon = Number(((sx / cnt) / geo.scale).toFixed(6));
      const firstC = dComms[0];
      return {
        province: fallbackProv || String((firstC && firstC[3]) || ""),
        district: String((firstC && firstC[1]) || ""),
        commune: String((firstC && (firstC[4] || firstC[0])) || ""),
        commune_key: firstC && firstC[0] ? `${dCode}|${firstC[0]}` : "",
        centroidLat: clat,
        centroidLon: clon,
      };
    }
  }
  return { province: fallbackProv, district: "", commune: "", commune_key: "", centroidLat: null, centroidLon: null };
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

function parseDontUpdate(text) {
  let s = String(text || "").trim();
  const hasCmd = /^\/update(?:_dont)?(?:@\w+)?(?:\s+|$)/i.test(s);
  if (hasCmd) {
    s = s.replace(/^\/update(?:_dont)?(?:@\w+)?\s*/i, "").trim();
  }
  const lines = s.split(/\r?\n/).map(l => l.trim()).filter(Boolean);
  if (lines.length < 2) return null;
  const hdr = lines[0];
  // Match header like "05-12-2026-Don't", "05-12-2026 - No Compromise", "2026-12-05-Don't"
  let isoDate = null;
  let title = "";
  const mDmy = hdr.match(/^(\d{1,2})[-/](\d{1,2})[-/](\d{4})\s*[-–—:]\s*(.+)$/);
  const mYmd = hdr.match(/^(\d{4})[-/](\d{1,2})[-/](\d{1,2})\s*[-–—:]\s*(.+)$/);
  if (mYmd) {
    isoDate = `${mYmd[1]}-${mYmd[2].padStart(2, "0")}-${mYmd[3].padStart(2, "0")}`;
    title = mYmd[4].trim();
  } else if (mDmy) {
    isoDate = `${mDmy[3]}-${mDmy[2].padStart(2, "0")}-${mDmy[1].padStart(2, "0")}`;
    title = mDmy[4].trim();
  }
  if (!isoDate || !title) return null;
  if (!hasCmd && !/(don'?t|no\s+compromise)/i.test(title)) return null;
  const rules = lines.slice(1);
  if (!rules.length) return null;
  return { isoDate, title, rules };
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

async function runMissingSummaryAlerts(env, targetDate = null, alertTimeLabel = null) {
  const khNow = new Date(Date.now() + 7 * 3600 * 1000);
  const khToday = khNow.toISOString().slice(0, 10);
  const hh = String(khNow.getUTCHours()).padStart(2, "0");
  const mm = String(khNow.getUTCMinutes()).padStart(2, "0");
  const timeTag = alertTimeLabel || (Number(mm) >= 15 && Number(hh) === 11 ? "11:20 AM (2nd Alert)" : (Number(hh) === 11 && Number(mm) < 15 ? "11:00 AM (1st Alert)" : `${hh}:${mm} ICT`));

  // Use targetDate if provided; otherwise today (Cambodia UTC+7), falling back to latest report_date if today has 0 rows (manual test on non-Saturday)
  let dateStr = targetDate || khToday;
  if (!targetDate) {
    const todayCntRow = await env.DB.prepare("SELECT COUNT(*) AS cnt FROM submissions WHERE report_date = ?").bind(khToday).first();
    if (!todayCntRow || Number(todayCntRow.cnt || 0) === 0) {
      const latestRow = await env.DB.prepare("SELECT MAX(report_date) AS latest FROM submissions").first();
      if (latestRow && latestRow.latest) dateStr = String(latestRow.latest).slice(0, 10);
    }
  }

  // All 65 official dealers (1 random user per missing dealer -> up to 65 users)
  const dealers = Object.keys(OFFICIAL_REGION_BY_DEALER);

  // Fetch all submissions for dateStr in one query
  const todayRes = await env.DB.prepare(
    `SELECT UPPER(dealer) AS dealer, telegram_user_id, telegram_username, telegram_full_name, key_issues, suggestions
     FROM submissions
     WHERE report_date = ?`
  ).bind(dateStr).all();
  const byDealer = {};
  for (const r of (todayRes.results || [])) {
    const d = String(r.dealer || "").trim().toUpperCase();
    if (!d) continue;
    if (!byDealer[d]) byDealer[d] = [];
    byDealer[d].push(r);
  }

  // Fallback pool: historical non-admin users per dealer (for dealers with 0 submits today)
  const histRes = await env.DB.prepare(
    `SELECT DISTINCT UPPER(dealer) AS dealer, telegram_user_id, telegram_username, telegram_full_name
     FROM submissions
     WHERE telegram_user_id IS NOT NULL AND telegram_user_id > 0 AND id NOT LIKE 'S28-%'`
  ).all();
  const histUsersByDealer = {};
  for (const r of (histRes.results || [])) {
    const d = String(r.dealer || "").trim().toUpperCase();
    const uid = Number(r.telegram_user_id || 0);
    if (!d || uid <= 0 || ADMIN_TELEGRAM_IDS.has(uid)) continue;
    if (!histUsersByDealer[d]) histUsersByDealer[d] = [];
    if (!histUsersByDealer[d].some(x => x.uid === uid)) {
      histUsersByDealer[d].push({
        uid,
        label: r.telegram_full_name || (r.telegram_username ? `@${r.telegram_username}` : `ID:${uid}`),
      });
    }
  }

  const ready = [];
  const missing = [];
  const alertedUsers = new Set();
  let dmSentCount = 0;

  for (const dCode of dealers) {
    const list = byDealer[dCode] || [];
    const hasIssues = list.some(r => String(r.key_issues || "").trim().length > 0);
    const hasSugg = list.some(r => String(r.suggestions || "").trim().length > 0);

    if (hasIssues && hasSugg) {
      ready.push({ dealer: dCode, count: list.length });
      continue;
    }

    // Build today's unique non-admin user list for this dealer
    const todayPool = [];
    const seen = new Set();
    for (const r of list) {
      const uid = Number(r.telegram_user_id || 0);
      if (uid <= 0 || ADMIN_TELEGRAM_IDS.has(uid) || seen.has(uid)) continue;
      seen.add(uid);
      todayPool.push({
        uid,
        label: r.telegram_full_name || (r.telegram_username ? `@${r.telegram_username}` : `ID:${uid}`),
      });
    }

    const useHist = todayPool.length === 0;
    const pool = useHist ? (histUsersByDealer[dCode] || []) : todayPool;
    // Randomly pick ONLY ONE user for this dealer (1 dealer = 1 random user -> max 65 users across all 65 dealers)
    const picked = pool.length > 0 ? pool[Math.floor(Math.random() * pool.length)] : null;
    let dmOk = false;

    if (picked) {
      const missingParts = [!hasIssues ? "បញ្ហាទីផ្សារ (Key Issues)" : null, !hasSugg ? "បញ្ហាត្រូវដោះស្រាយ (Suggestions)" : null].filter(Boolean).join(" & ");
      const userAlert =
        `⚠️ <b>Missing Summary Alert [${timeTag}] — ${dCode} (${dateStr})</b>\n\n` +
        `សួស្តីក្រុមការងារ <b>${dCode}</b>!\n` +
        `ម៉ោង <b>${timeTag}</b> ហើយ ប៉ុន្តែដេប៉ូ <b>${dCode}</b> មិនទាន់ឃើញបញ្ចូល៖\n` +
        `• ❌ <b>${missingParts}</b>\n\n` +
        `សូមមេត្តាចូលបំពេញ <b>សរុបចុងក្រោយ (Final Summary)</b> ជាបន្ទាន់តាម Mini App ខាងក្រោម (ក្នុង ១ ដេប៉ូអាចផ្ញើបានតែ ១ ប៉ុណ្ណោះ)៖`;
      alertedUsers.add(picked.uid);
      const sent = await sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, picked.uid, userAlert, {
        inline_keyboard: [[{ text: "📋 Fill Missing Summary Now", web_app: { url: MINI_APP_URL } }]],
      });
      dmOk = Boolean(sent && sent.ok);
      if (dmOk) dmSentCount++;
    }

    missing.push({
      dealer: dCode,
      didSurvey: list.length > 0,
      hasIssues,
      hasSugg,
      poolSize: pool.length,
      fromHist: useHist,
      pickedUid: picked ? picked.uid : null,
      pickedLabel: picked ? picked.label : "None",
      dmOk,
    });
  }

  // Send consolidated Summary Status Report to Admin (5400514256), auto-chunked under Telegram's 4096-char limit
  const header =
    `⏰ <b>${timeTag} — All 65 Dealers Summary Check (${dateStr})</b>\n` +
    `Total Dealers: <b>${dealers.length}</b>\n` +
    `✅ <b>Ready (${ready.length}):</b> ${ready.length ? ready.map(r => r.dealer).join(", ") : "None"}\n` +
    `🔴 <b>Missing Summary (${missing.length})</b> | 📨 DM Sent: <b>${dmSentCount}/${missing.length}</b>\n`;

  const lines = missing.map((m, i) => {
    const missLbl = [!m.hasIssues ? "បញ្ហាទីផ្សារ" : null, !m.hasSugg ? "បញ្ហាត្រូវដោះស្រាយ" : null].filter(Boolean).join(", ");
    const tag = m.didSurvey ? "" : "[Not Survey] ";
    const srcTag = m.fromHist ? " prev" : "";
    const who = m.poolSize > 0
      ? `1/${m.poolSize}${srcTag}: ${m.pickedLabel} (${m.dmOk ? "✅" : "⚠️"})`
      : "No user found";
    return `${i + 1}. <b>${m.dealer}</b> ${tag}— ${missLbl} (${who})`;
  });

  const kb = { inline_keyboard: [[{ text: "📊 Open Admin Report", web_app: { url: MINI_APP_URL } }]] };
  if (!lines.length) {
    await sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, 5400514256, header + "\n🎉 All 65 dealers completed their Summary!", kb);
  } else {
    const chunks = [];
    let cur = header + "\n";
    for (const ln of lines) {
      if ((cur + ln + "\n").length > 3600) {
        chunks.push(cur.trimEnd());
        cur = "";
      }
      cur += ln + "\n";
    }
    if (cur.trim()) chunks.push(cur.trimEnd());
    for (let c = 0; c < chunks.length; c++) {
      await sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, 5400514256, chunks[c], c === chunks.length - 1 ? kb : null);
    }
  }

  return { ok: true, date: dateStr, alertTime: timeTag, totalDealers: dealers.length, ready: ready.length, missing: missing.length, alertedUsers: alertedUsers.size, dmSentCount };
}

export default {
  async scheduled(event, env, ctx) {
    // Runs at 04:00 UTC (11:00 AM ICT - 1st Alert) AND 04:20 UTC (11:20 AM ICT - 2nd Alert) every Saturday
    const cron = String(event && event.cron || "");
    const label = cron.startsWith("20 ") ? "11:20 AM (2nd Alert)" : "11:00 AM (1st Alert)";
    ctx.waitUntil(runMissingSummaryAlerts(env, null, label));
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

          // Auto-discover Dealer -> Topic message_thread_id in Market Improvement Report group (-1002068550887)
          if (Number(chatId) === REPORT_GROUP_CHAT_ID && msg.message_thread_id) {
            const topicTitle = msg.forum_topic_created?.name
              || msg.forum_topic_edited?.name
              || msg.reply_to_message?.forum_topic_created?.name
              || msg.reply_to_message?.forum_topic_edited?.name
              || "";
            const detectedDlr = extractDealerFromTopicName(topicTitle) || extractDealerFromTopicName(txt);
            if (detectedDlr) {
              ctx.waitUntil(saveDealerTopic(env, detectedDlr, msg.message_thread_id, topicTitle || detectedDlr));
            }
            if ((cmd === "/bind_topic" || cmd === "/topic") && isAdmin) {
              const argDlr = String(txt.split(/\s+/)[1] || detectedDlr || "").trim().toUpperCase();
              if (argDlr && OFFICIAL_DEALER_CODES.has(argDlr)) {
                ctx.waitUntil((async () => {
                  await saveDealerTopic(env, argDlr, msg.message_thread_id, topicTitle || argDlr);
                  await sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, `✅ Bound dealer <b>${argDlr}</b> → Topic ID <code>${msg.message_thread_id}</code>`, null, msg.message_thread_id);
                })());
              }
              return jsonResponse({ ok: true });
            }
          }

          const parsedDont = isAdmin ? parseDontUpdate(txt) : null;
          const parsedSched = (!parsedDont && isAdmin) ? parsePresentationSchedule(txt) : null;
          if (parsedDont) {
            let store = { byDate: {}, latest: null };
            try {
              const raw = await env.ASSETS_KV.get("weekly_dont_rules.json");
              if (raw) store = JSON.parse(raw);
              if (!store || typeof store !== "object") store = { byDate: {}, latest: null };
              if (!store.byDate || typeof store.byDate !== "object") store.byDate = {};
            } catch (_) { store = { byDate: {}, latest: null }; }
            const entry = {
              date: parsedDont.isoDate,
              title: parsedDont.title,
              rules: parsedDont.rules,
              updatedAt: new Date().toISOString(),
              updatedBy: fromId,
            };
            store.byDate[parsedDont.isoDate] = entry;
            store.latest = entry;
            await env.ASSETS_KV.put("weekly_dont_rules.json", JSON.stringify(store));
            const preview = parsedDont.rules.slice(0, 3).join("\n") + (parsedDont.rules.length > 3 ? `\n… (+${parsedDont.rules.length - 3} more)` : "");
            const okMsg =
              `✅ <b>Updated ${parsedDont.title} (${parsedDont.isoDate})</b>\n` +
              `Saved <b>${parsedDont.rules.length}</b> rules to live report!\n\n${preview}`;
            ctx.waitUntil(sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, okMsg));
          } else if (cmd === "/update" && isAdmin) {
            const helpUpdate =
              `📝 <b>How to update Don't / No Compromise:</b>\nSend in this format:\n\n` +
              `<code>/update\n05-12-2026-Don't\n1. Rule line 1\n2. Rule line 2</code>\n\n` +
              `Or for No Compromise:\n<code>/update\n05-12-2026-No Compromise\n1. Rule line 1</code>`;
            ctx.waitUntil(sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, helpUpdate));
          } else if (parsedSched) {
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
            const cardText = `📋 <b>CMFB Market Survey</b>\nសូមចុចប៊ូតុងខាងក្រោមដើម្បីបើកទម្រង់ស្ទង់មតិ។`;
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
            const isGroup = msg.chat.type === "group" || msg.chat.type === "supergroup";
            const threadId = msg.message_thread_id || null;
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
            const statsBtn = isGroup
              ? { text: "📊 Open Admin Report & Map", url: DIRECT_MINI_APP_LINK }
              : { text: "📊 Open Admin Report & Map", web_app: { url: MINI_APP_URL } };
            ctx.waitUntil(sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, summary, {
              inline_keyboard: [[statsBtn]],
            }, threadId));
          } else if (cmd === "/start" || cmd === "/survey" || cmd === "/menu" || cmd === "/help") {
            const isGroup = msg.chat.type === "group" || msg.chat.type === "supergroup";
            const threadId = msg.message_thread_id || null;
            const greeting = isGroup
              ? `📋 <b>CMFB Market Survey (General Trade)</b>\n\nសូមចុចប៊ូតុងខាងក្រោមដើម្បីបើកទម្រង់ស្ទង់មតិ (New Survey) និងមើលប្រវត្តិ (Submission History)៖`
              : (isAdmin
                ? `🛡️ <b>CMFB Market Survey — Admin Access (ID: ${fromId})</b>\n\nYou have full access to:\n• ⊕ New Survey\n• 🕒 Submission History\n• 📊 Generate Report (Sheet 1 + Map)\n• 🗺️ Map Dashboard\n\nTap below to launch:`
                : `📋 <b>CMFB Market Survey (General Trade)</b>\n\nសូមចុចប៊ូតុងខាងក្រោមដើម្បីបើកទម្រង់ស្ទង់មតិ (New Survey) និងមើលប្រវត្តិ (Submission History)៖`);
            const btnLabel = (!isGroup && isAdmin) ? "🛡️ Open CMFB Admin Platform" : "📋 Open CMFB Market Survey";
            const startBtn = isGroup
              ? { text: btnLabel, url: DIRECT_MINI_APP_LINK }
              : { text: btnLabel, web_app: { url: MINI_APP_URL } };
            ctx.waitUntil(sendTelegramMessage(env.TELEGRAM_BOT_TOKEN, chatId, greeting, {
              inline_keyboard: [[startBtn]],
            }, threadId));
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

      // 1c. Lightweight App Version Check for Auto-Reload on Telegram Mini App WebViews
      if (path === "/api/app-version" && request.method === "GET") {
        const html = await env.ASSETS_KV.get("index.html");
        const verMatch = html ? html.match(/CMFB_BUILD_VER\s*=\s*"([^"]+)"/) : null;
        return jsonResponse({ version: verMatch ? verMatch[1] : String(html ? html.length : 0) }, 200, { "Cache-Control": "no-store" });
      }

      // 1b. Public/Admin GET Weekly Don't / No Compromise Rules (updated via Telegram /update)
      if (path === "/api/weekly-rules" && request.method === "GET") {
        const raw = await env.ASSETS_KV.get("weekly_dont_rules.json");
        return new Response(raw || JSON.stringify({ byDate: {}, latest: null }), {
          status: 200,
          headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "no-store",
            "Access-Control-Allow-Origin": "*",
          },
        });
      }

      const caller = await resolveCaller(request, env);

      // 2. Identity & Role Check
      if (path === "/api/me" && request.method === "GET") {
        return jsonResponse({
          userId: caller.userId,
          username: caller.username,
          fullName: caller.fullName,
          isAdmin: caller.isAdmin,
          allowedTabs: caller.isAdmin ? ["new", "history", "report", "map"] : ["new", "history"],
        });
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
                  key_issues, suggestions, payload_json, map_scores_json,
                  telegram_user_id, telegram_username, telegram_full_name, created_at
           FROM submissions
           WHERE id NOT LIKE 'S28-%'
           ${requestedDate ? "AND report_date = ?" : ""}
           ORDER BY created_at DESC LIMIT 5000`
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

      // 4b. Admin-only (5400514256): Upload static KV asset & batch seed D1
      const kvPutMatch = path.match(/^\/api\/admin\/kv\/([^/]+)$/);
      if (kvPutMatch && request.method === "PUT") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const key = decodeURIComponent(kvPutMatch[1]);
        const allowedKeys = new Set(["index.html", "kml_territories.json", "kml_communes.json", "survey_2026_11_28.json"]);
        if (!allowedKeys.has(key)) return jsonResponse({ error: "Invalid asset key" }, 400);
        const text = await request.text();
        await env.ASSETS_KV.put(key, text);
        console.log(JSON.stringify({ event: "kv_asset_updated", key, bytes: text.length }));
        return jsonResponse({ ok: true, key, bytes: text.length });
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

      // 4c. Admin-only (5400514256): Backfill lat, lon, province, district, commune, commune_key & fix fake Phnom Penh fallback rows
      if (path === "/api/admin/backfill-geo" && request.method === "POST") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const allRes = await env.DB.prepare(
          `SELECT id, report_date, region, dealer, location_text, lat, lon, province, district, commune, commune_key, payload_json
           FROM submissions
           WHERE id NOT LIKE 'S28-%'
           LIMIT 5000`
        ).all();
        const allRows = allRes.results || [];
        // Build per-dealer mode of REAL visited communes (excluding fake 11.556374, 104.92821 fallback)
        const dealerCommCounts = {};
        const dealerModeGeo = {};
        for (const r of allRows) {
          const d = String(r.dealer || "").trim().toUpperCase();
          const la = Number(r.lat), lo = Number(r.lon);
          if (!d || !Number.isFinite(la) || !Number.isFinite(lo) || isFakePhnomPenhFallback(la, lo)) continue;
          if (!r.commune || r.commune === "សង្កាត់បឹងកេងកងទី ១") continue;
          const ck = String(r.commune_key || `${d}|${r.commune}`);
          if (!dealerCommCounts[d]) dealerCommCounts[d] = {};
          if (!dealerCommCounts[d][ck]) {
            dealerCommCounts[d][ck] = { cnt: 0, lat: la, lon: lo, province: r.province, district: r.district, commune: r.commune, commune_key: r.commune_key };
          }
          dealerCommCounts[d][ck].cnt++;
        }
        for (const [d, map] of Object.entries(dealerCommCounts)) {
          let best = null;
          for (const v of Object.values(map)) {
            if (!best || v.cnt > best.cnt) best = v;
          }
          if (best) dealerModeGeo[d] = best;
        }

        const geoCacheAll = await loadGeoCache(env);
        const validCommsByD = {};
        if (geoCacheAll && geoCacheAll.comms) {
          for (const [dk, list] of Object.entries(geoCacheAll.comms)) {
            if (dk === "_scale" || !Array.isArray(list)) continue;
            validCommsByD[dk] = new Set(list.map(c => String(c[4] || c[0] || "")));
          }
        }
        const stmt = env.DB.prepare(
          `UPDATE submissions
           SET region = ?, lat = ?, lon = ?, province = ?, district = ?, commune = ?, commune_key = ?, payload_json = ?
           WHERE id = ?`
        );
        const updates = [];
        let latFilled = 0, fakeFixed = 0, outOfDealerFixed = 0, geoFilled = 0, payloadSynced = 0, regionFixed = 0;
        for (const r of allRows) {
          const d = String(r.dealer || "").trim().toUpperCase();
          const offReg = OFFICIAL_REGION_BY_DEALER[d] || String(r.region || "R1").trim().toUpperCase();
          const curReg = String(r.region || "").trim().toUpperCase();
          const isWrongRegion = curReg !== offReg;
          let lat = r.lat !== null && r.lat !== undefined && r.lat !== "" ? Number(r.lat) : NaN;
          let lon = r.lon !== null && r.lon !== undefined && r.lon !== "" ? Number(r.lon) : NaN;
          const isFake = isFakePhnomPenhFallback(lat, lon) || (r.commune === "សង្កាត់បឹងកេងកងទី ១" && !["CA1","CA2","CA3","CA4","CA5","CA6","CA7","CA8","CA9"].includes(d));
          const isOutOfDealer = Boolean(validCommsByD[d] && r.commune && !validCommsByD[d].has(String(r.commune)));

          let payload = {};
          try { payload = JSON.parse(r.payload_json || "{}"); } catch (_) {}
          const pLat = Number(payload.gps_latitude ?? payload.lat);
          const pLon = Number(payload.gps_longitude ?? payload.lon);
          const payloadHasFake = isFakePhnomPenhFallback(pLat, pLon) ||
            String(payload.gps_location || "").includes("11.556374") ||
            String(payload.gps_location || "").includes("104.92821") ||
            String(payload.commune || "") === "សង្កាត់បឹងកេងកងទី ១";
          const payloadOutOfSync = payloadHasFake ||
            (Number.isFinite(lat) && Number.isFinite(lon) && (!Number.isFinite(pLat) || !Number.isFinite(pLon) || Math.abs(pLat - lat) > 0.0001 || Math.abs(pLon - lon) > 0.0001)) ||
            (r.commune && String(payload.commune || "") !== String(r.commune)) ||
            (String(payload.region || "").trim().toUpperCase() !== offReg);

          const needsGeoFix = isFake || isOutOfDealer || !Number.isFinite(lat) || !Number.isFinite(lon) || !r.province || !r.district || !r.commune || !r.commune_key;
          if (!needsGeoFix && !payloadOutOfSync && !isWrongRegion) continue;
          if (isOutOfDealer && !isFake) outOfDealerFixed++;
          if (isWrongRegion) regionFixed++;
          if (payloadOutOfSync) payloadSynced++;

          let prov = String(r.province || ""), dist = String(r.district || ""), comm = String(r.commune || ""), commKey = String(r.commune_key || "");
          if (needsGeoFix) {
            const gpsStr = String(payload.gps_location || "").trim();
            if (isFake) {
              lat = NaN; lon = NaN;
              fakeFixed++;
            } else if ((!Number.isFinite(lat) || !Number.isFinite(lon)) && gpsStr) {
              const mg = gpsStr.match(/(-?\d+(?:\.\d+)?)[\s,]+(-?\d+(?:\.\d+)?)/);
              if (mg) {
                const a = Number(mg[1]), b = Number(mg[2]);
                if (Number.isFinite(a) && Number.isFinite(b) && a >= 9 && a <= 16 && b >= 101 && b <= 109 && !isFakePhnomPenhFallback(a, b)) {
                  lat = a; lon = b;
                  latFilled++;
                }
              }
            }

            const locHint = `${r.location_text || ""} ${payload.location_of_visit_text || ""}`.trim();
            prov = ""; dist = ""; comm = ""; commKey = "";
            if (Number.isFinite(lat) && Number.isFinite(lon)) {
              const res = await resolveGeoFromLatLon(env, lat, lon, d, locHint);
              prov = res.province; dist = res.district; comm = res.commune; commKey = res.commune_key;
            } else {
              const geo = await loadGeoCache(env);
              const dComms = (geo && Array.isArray(geo.comms[d])) ? geo.comms[d] : [];
              let textMatched = null;
              if (locHint && dComms.length) {
                const hintLow = locHint.toLowerCase();
                for (const c of dComms) {
                  const en = String(c[0] || "").trim().toLowerCase();
                  const kh = String(c[4] || "").trim();
                  const khShort = kh.replace(/^(ឃុំ|សង្កាត់)/, "").trim();
                  if ((kh && locHint.includes(kh)) || (khShort.length >= 3 && locHint.includes(khShort)) || (en.length >= 4 && hintLow.includes(en))) {
                    textMatched = c; break;
                  }
                }
              }
              if (textMatched) {
                const res = await resolveGeoFromLatLon(env, NaN, NaN, d, locHint);
                lat = res.centroidLat; lon = res.centroidLon;
                prov = res.province; dist = res.district; comm = res.commune; commKey = res.commune_key;
                latFilled++;
              } else if (dealerModeGeo[d]) {
                const m = dealerModeGeo[d];
                lat = m.lat; lon = m.lon;
                prov = m.province; dist = m.district; comm = m.commune; commKey = m.commune_key;
                latFilled++;
              } else {
                const res = await resolveGeoFromLatLon(env, NaN, NaN, d, locHint);
                lat = res.centroidLat; lon = res.centroidLon;
                prov = res.province; dist = res.district; comm = res.commune; commKey = res.commune_key;
                latFilled++;
              }
            }
            if (prov || dist || comm || commKey) geoFilled++;
          }

          payload.region = offReg;
          payload.dealer = d;
          if (Number.isFinite(lat) && Number.isFinite(lon)) {
            payload.lat = lat;
            payload.lon = lon;
            payload.gps_latitude = lat;
            payload.gps_longitude = lon;
            payload.gps_location = `${lat} ${lon}`;
          }
          payload.province = prov;
          payload.district = dist;
          payload.commune = comm;
          payload.commune_key = commKey;

          updates.push(stmt.bind(
            offReg,
            Number.isFinite(lat) ? lat : null,
            Number.isFinite(lon) ? lon : null,
            prov, dist, comm, commKey, JSON.stringify(payload), r.id
          ));
        }
        for (let i = 0; i < updates.length; i += 100) {
          await env.DB.batch(updates.slice(i, i + 100));
        }
        return jsonResponse({ ok: true, scanned: allRows.length, updated: updates.length, fakeFixed, outOfDealerFixed, latFilled, geoFilled, payloadSynced, regionFixed });
      }

      // 4d. Admin-only (5400514256): Get / Save Telegram Dealer -> Topic ID mappings & Send Generated Report PNG to Group -1002068550887
      if (path === "/api/admin/telegram-topics" && request.method === "GET") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const topics = await loadDealerTopics(env);
        return jsonResponse({ ok: true, chatId: REPORT_GROUP_CHAT_ID, topics });
      }

      if (path === "/api/admin/telegram-topics" && request.method === "PUT") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        const body = await request.json();
        if (body && body.dealer && body.threadId) {
          const updated = await saveDealerTopic(env, body.dealer, body.threadId, body.topicName || "");
          return jsonResponse({ ok: true, topics: updated });
        }
        return jsonResponse({ ok: false, error: "dealer and threadId are required" }, 400);
      }

      if (path === "/api/admin/send-report-telegram" && request.method === "POST") {
        if (!caller.isAdmin) return jsonResponse({ error: "Admin access required (Telegram ID 5400514256)" }, 403);
        if (!env.TELEGRAM_BOT_TOKEN) return jsonResponse({ ok: false, error: "TELEGRAM_BOT_TOKEN not configured" }, 500);
        const form = await request.formData();
        const file = form.get("file");
        const dealer = String(form.get("dealer") || "").trim().toUpperCase();
        const regionDealer = String(form.get("regionDealer") || dealer).trim().toUpperCase();
        const reportDate = String(form.get("reportDate") || "").trim();
        const overrideTid = Number(form.get("threadId") || 0);
        if (!file || !dealer) return jsonResponse({ ok: false, error: "file and dealer are required" }, 400);

        const topics = await loadDealerTopics(env);
        let threadId = overrideTid || Number(topics[dealer]?.threadId || 0);
        if (overrideTid > 0) {
          await saveDealerTopic(env, dealer, overrideTid, regionDealer);
        }
        if (!threadId) {
          return jsonResponse({
            ok: false,
            needTopicId: true,
            dealer,
            regionDealer,
            chatId: REPORT_GROUP_CHAT_ID,
            error: `Topic ID for ${dealer} is not mapped yet in Market Improvement Report (-1002068550887).`,
          }, 400);
        }

        const caption = String(form.get("caption") || `📊 <b>Market Improvement Report: ${regionDealer}</b>\n📅 Date: <b>${reportDate}</b>`);
        const tgForm = new FormData();
        tgForm.append("chat_id", String(REPORT_GROUP_CHAT_ID));
        tgForm.append("message_thread_id", String(threadId));
        tgForm.append("caption", caption);
        tgForm.append("parse_mode", "HTML");
        const filename = `Market_Improvement_Report_${regionDealer}_${reportDate || "latest"}.png`;
        tgForm.append("document", file, filename);

        const tgRes = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendDocument`, {
          method: "POST",
          body: tgForm,
        });
        const tgJson = await tgRes.json().catch(() => ({ ok: false, description: "Invalid Telegram response" }));
        if (!tgJson.ok) {
          return jsonResponse({ ok: false, error: tgJson.description || "Telegram sendDocument failed", dealer, threadId }, 502);
        }
        return jsonResponse({ ok: true, dealer, regionDealer, threadId, messageId: tgJson.result?.message_id || null });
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
          // Regular field users see ONLY their own submissions since the last Saturday 15:00 PM (Cambodia UTC+7) cutoff!
          sql += " AND telegram_user_id = ? AND created_at >= ?";
          binds.push(caller.userId, getLastSaturday1500SqliteUtc());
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
        const ownRows = res.results || [];
        let mergedRows = [...ownRows];
        // Also include Final Summary submissions from ANY teammate in the same dealer(s) this week!
        if (!caller.isAdmin) {
          const cutoff = getLastSaturday1500SqliteUtc();
          const dealerSet = new Set(ownRows.map(r => String(r.dealer || "").trim().toUpperCase()).filter(Boolean));
          if (dealerFilter) dealerSet.add(dealerFilter.trim().toUpperCase());
          const dealersArr = [...dealerSet];
          if (dealersArr.length > 0) {
            const ph = dealersArr.map(() => "?").join(",");
            const teamSql = `SELECT id, report_date, region, dealer, report_type, group_no, member_no,
                                    outlet_name, outlet_type, is_new_outlet, phone, location_text,
                                    lat, lon, province, district, commune, commune_key,
                                    key_issues, suggestions, payload_json,
                                    telegram_user_id, telegram_username, telegram_full_name,
                                    created_at, updated_at
                             FROM submissions
                             WHERE id NOT LIKE 'S28-%'
                               AND UPPER(dealer) IN (${ph})
                               AND created_at >= ?
                               AND telegram_user_id != ?
                               AND (
                                 TRIM(COALESCE(key_issues,'')) != ''
                                 OR TRIM(COALESCE(suggestions,'')) != ''
                                 OR LOWER(COALESCE(outlet_name,'')) LIKE '%summary%'
                                 OR outlet_name LIKE '%សរុប%'
                                 OR outlet_name LIKE '%សង្ខេប%'
                                 OR outlet_name LIKE '%ចុងក្រោយ%'
                               )
                             ORDER BY created_at DESC LIMIT 30`;
            const teamRes = await env.DB.prepare(teamSql).bind(...dealersArr, cutoff, caller.userId).all();
            const seenIds = new Set(mergedRows.map(r => r.id));
            for (const tr of (teamRes.results || [])) {
              if (!seenIds.has(tr.id)) {
                tr._isTeamSummary = true;
                mergedRows.push(tr);
                seenIds.add(tr.id);
              }
            }
          }
        }
        const items = mergedRows.map(row => {
          let payload = {};
          try { payload = JSON.parse(row.payload_json || "{}"); } catch (_) {}
          const normDealer = String(row.dealer || "").trim().toUpperCase();
          const normRegion = OFFICIAL_REGION_BY_DEALER[normDealer] || row.region;
          return {
            ...payload,
            _id: row.id,
            id: row.id,
            report_date: row.report_date,
            region: normRegion,
            dealer: normDealer || row.dealer,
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
            gps_latitude: row.lat,
            gps_longitude: row.lon,
            gps_location: (row.lat !== null && row.lat !== undefined && row.lon !== null && row.lon !== undefined) ? `${row.lat} ${row.lon}` : "",
            province: row.province,
            district: row.district,
            commune: row.commune,
            key_issues_detail: row.key_issues,
            initiative_idea_suggestion: row.suggestions,
            telegram_user_id: row.telegram_user_id,
            telegram_username: row.telegram_username,
            telegram_full_name: row.telegram_full_name,
            _isTeamSummary: Boolean(row._isTeamSummary),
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
        const dealer = String(body.dealer || "CA1").trim().toUpperCase();
        const region = OFFICIAL_REGION_BY_DEALER[dealer] || String(body.region || "R1").trim().toUpperCase();
        const outletName = String(body.outlet_name || "").trim();
        if (!outletName) {
          return jsonResponse({ ok: false, error: "outlet_name is required" }, 400);
        }

        // Enforce ONLY ONE Final Summary (សរុបចុងក្រោយ) per dealer per date!
        if (isSummaryOutletName(outletName)) {
          const existingSum = await env.DB.prepare(
            `SELECT id, outlet_name, telegram_full_name, telegram_username
             FROM submissions
             WHERE report_date = ? AND UPPER(dealer) = ? AND id != ?
               AND (
                 LOWER(COALESCE(outlet_name,'')) LIKE '%summary%'
                 OR LOWER(COALESCE(outlet_name,'')) LIKE '%overall%'
                 OR outlet_name LIKE '%សរុប%'
                 OR outlet_name LIKE '%សង្ខេប%'
                 OR outlet_name LIKE '%ចុងក្រោយ%'
                 OR outlet_name LIKE '%បញ្ហាទីផ្សារ%'
               )
             LIMIT 1`
          ).bind(reportDate, dealer, id).first();
          if (existingSum) {
            const byWho = existingSum.telegram_full_name || (existingSum.telegram_username ? `@${existingSum.telegram_username}` : "ក្រុមការងារ");
            return jsonResponse({
              ok: false,
              duplicateSummary: true,
              existingId: existingSum.id,
              error: `ដេប៉ូ ${dealer} មាន សរុបចុងក្រោយ រួចហើយ! ក្នុង ១ ដេប៉ូអាចផ្ញើបានតែ ១ ប៉ុណ្ណោះ`,
            }, 409);
          }
        }

        const outletType = normalizeOutletType(body.outlet_type);
        let lat = body.lat !== undefined && body.lat !== "" && body.lat !== null ? Number(body.lat)
          : (body.gps_latitude !== undefined && body.gps_latitude !== "" && body.gps_latitude !== null ? Number(body.gps_latitude) : null);
        let lon = body.lon !== undefined && body.lon !== "" && body.lon !== null ? Number(body.lon)
          : (body.gps_longitude !== undefined && body.gps_longitude !== "" && body.gps_longitude !== null ? Number(body.gps_longitude) : null);
        if ((!Number.isFinite(lat) || !Number.isFinite(lon)) && body.gps_location) {
          const mg = String(body.gps_location).trim().match(/(-?\d+(?:\.\d+)?)[\s,]+(-?\d+(?:\.\d+)?)/);
          if (mg) {
            const a = Number(mg[1]), b = Number(mg[2]);
            if (Number.isFinite(a) && Number.isFinite(b) && a >= 9 && a <= 16 && b >= 101 && b <= 109) {
              lat = a; lon = b;
            }
          }
        }
        if (isFakePhnomPenhFallback(lat, lon)) {
          lat = NaN; lon = NaN;
        }
        let prov = String(body.province || "").trim();
        let dist = String(body.district || "").trim();
        let comm = String(body.commune || "").trim();
        let commKey = String(body.commune_key || "").trim();
        const locHint = `${body.location_of_visit_text || ""} ${body.gps_location || ""}`.trim();
        if (!prov || !dist || !comm || !commKey || !Number.isFinite(lat) || !Number.isFinite(lon)) {
          const resolved = await resolveGeoFromLatLon(env, lat, lon, dealer, locHint);
          if ((!Number.isFinite(lat) || !Number.isFinite(lon)) && Number.isFinite(resolved.centroidLat) && Number.isFinite(resolved.centroidLon)) {
            lat = resolved.centroidLat;
            lon = resolved.centroidLon;
          }
          if (!prov) prov = resolved.province;
          if (!dist) dist = resolved.district;
          if (!comm) comm = resolved.commune;
          if (!commKey) commKey = resolved.commune_key;
        }
        // Keep payload_json 100% synced with official region & verified in-dealer geo/GPS
        body.region = region;
        body.dealer = dealer;
        if (Number.isFinite(lat) && Number.isFinite(lon)) {
          body.lat = lat;
          body.lon = lon;
          body.gps_latitude = lat;
          body.gps_longitude = lon;
          body.gps_location = `${lat} ${lon}`;
        }
        body.province = prov;
        body.district = dist;
        body.commune = comm;
        body.commune_key = commKey;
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
             province = excluded.province,
             district = excluded.district,
             commune = excluded.commune,
             commune_key = excluded.commune_key,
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
          String(body.phone_number_outlet || body.phone_number || ""),
          String(body.location_of_visit_text || ""),
          Number.isFinite(lat) ? lat : null,
          Number.isFinite(lon) ? lon : null,
          prov,
          dist,
          comm,
          commKey,
          String(body.key_issues_detail || ""),
          String(body.initiative_idea_suggestion || ""),
          JSON.stringify(body),
          uid,
          uname,
          ufull
        ).run();

        console.log(JSON.stringify({ event: "submission_saved", id, region, dealer, outletType, uid }));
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

      // 6. Serve Production Responsive Frontend HTML
      if (path === "/" || path === "/survey" || path === "/app") {
        const html = await env.ASSETS_KV.get("index.html");
        if (!html) {
          return new Response("Frontend asset index.html is not uploaded yet.", { status: 503 });
        }
        return new Response(html, {
          headers: {
            "Content-Type": "text/html; charset=utf-8",
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "Expires": "0",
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
