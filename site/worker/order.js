// البند 89: استقبال طلبات المتجر (Cloudflare Worker في حساب صاحب المشروع).
// يستقبل الطلب من homeanab.com/store/ ويرسله بريداً إلى بريد صاحب المشروع عبر Email Routing.
// الإعداد في Cloudflare (Workers ← homeanab-order ← Settings):
//   - Bindings ← Send Email: الاسم ORDER_MAIL، وDestination = بريد صاحب المشروع (موثّق في Email Routing).
//   - Variables: TO = البريد نفسه، FROM = orders@homeanab.com
// لا يحفظ شيئاً: الطلب يُرسل بريداً فقط.
import { EmailMessage } from "cloudflare:email";

const ORIGINS = ["https://homeanab.com", "https://www.homeanab.com", "http://homeanab.com"];
const PRODUCTS = {
  year: { name: "تفعيل لمدة سنة", price: "29" },
  life: { name: "تفعيل مدى الحياة", price: "132.30" },
  hp: { name: "جهاز HP Mini + تفعيل مدى الحياة", price: "315" },
};

function cors(origin) {
  return {
    "Access-Control-Allow-Origin": ORIGINS.includes(origin) ? origin : ORIGINS[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Vary": "Origin",
  };
}
const clean = (v, n) => String(v || "").replace(/[\r\n\t]+/g, " ").trim().slice(0, n);
const b64 = (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s)));

export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "";
    const h = cors(origin);
    if (req.method === "OPTIONS") return new Response(null, { headers: h });
    if (req.method !== "POST" || !ORIGINS.includes(origin)) return new Response("no", { status: 403, headers: h });
    let o;
    try { o = await req.json(); } catch { return new Response("bad json", { status: 400, headers: h }); }
    const p = PRODUCTS[o.product];
    const d = {
      order: clean(o.order, 12), name: clean(o.name, 80), phone: clean(o.phone, 30), email: clean(o.email, 120),
      device: clean(o.device, 60), address: clean(o.address, 200), note: clean(o.note, 200), lang: clean(o.lang, 5),
    };
    if (!p || !/^HA-\d{4}$/.test(d.order) || !d.name || !d.phone || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.email)
        || (o.product !== "hp" && !d.device) || (o.product === "hp" && !d.address)) {
      return new Response("missing", { status: 400, headers: h });
    }
    const body = [
      `طلب جديد من متجر HOME ANAB`,
      ``,
      `رقم الطلب: ${d.order}`,
      `المنتج: ${p.name}`,
      `المبلغ: ${p.price} €`,
      ``,
      `الاسم: ${d.name}`,
      `الهاتف: ${d.phone}`,
      `البريد: ${d.email}`,
      d.device ? `رقم الجهاز: ${d.device}` : `العنوان: ${d.address}`,
      d.note ? `ملاحظة: ${d.note}` : ``,
      `لغة الصفحة: ${d.lang}`,
      ``,
      `تحقق من وصول ${p.price} € في Revolut مع رقم الطلب ${d.order} في الملاحظة، ثم أرسل الكود.`,
    ].join("\r\n");
    const subject = `طلب ${d.order}: ${p.name} - ${d.name}`;
    const raw = [
      `From: HOME ANAB <${env.FROM}>`,
      `To: <${env.TO}>`,
      `Reply-To: <${d.email}>`,
      `Subject: =?UTF-8?B?${b64(subject)}?=`,
      `Message-ID: <${d.order}.${Date.now()}@homeanab.com>`,
      `Date: ${new Date().toUTCString()}`,
      `MIME-Version: 1.0`,
      `Content-Type: text/plain; charset=UTF-8`,
      `Content-Transfer-Encoding: base64`,
      ``,
      b64(body).replace(/.{76}/g, "$&\r\n"),
    ].join("\r\n");
    try {
      await env.ORDER_MAIL.send(new EmailMessage(env.FROM, env.TO, raw));
    } catch (e) {
      return new Response("mail failed", { status: 502, headers: h });
    }
    return new Response(JSON.stringify({ ok: true, order: d.order }), { headers: { ...h, "Content-Type": "application/json" } });
  },
};
