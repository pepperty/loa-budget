// api/line/webhook.js
import https from 'https';
import dns from 'dns';

// ✅ ใช้ "nodejs" แทน "nodejs18.x"
// ถ้า region ทำให้ build ติด ให้ลบ property regions ทิ้งได้เช่นกัน
export const config = {
  runtime: 'nodejs',
  regions: ['hkg1', 'sin1', 'icn1'], // (ตัวเลือก) เอาออกได้ถ้าไม่ต้องการ
};

const ipv4Lookup = (hostname, opts, cb) => dns.lookup(hostname, { family: 4, all: false }, cb);

function httpsJson({ path, method = 'GET', headers = {}, body }) {
  return new Promise((resolve, reject) => {
    const data = body ? JSON.stringify(body) : undefined;
    const req = https.request({
      hostname: 'api.line.me',
      port: 443,
      path,
      method,
      headers: {
        'User-Agent': 'loa-budget/1.0',
        ...(data ? { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(data) } : {}),
        ...headers,
      },
      lookup: ipv4Lookup,                 // บังคับ IPv4 ช่วยลด TLS error
      timeout: 7000,
      agent: new https.Agent({ keepAlive: true }),
    }, (res) => {
      let buf = '';
      res.on('data', (c) => (buf += c));
      res.on('end', () => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          try { resolve(buf ? JSON.parse(buf) : {}); } catch { resolve({}); }
        } else {
          reject(new Error(`LINE ${res.statusCode}: ${buf}`));
        }
      });
    });
    req.on('error', reject);
    req.on('timeout', () => req.destroy(new Error('timeout')));
    if (data) req.write(data);
    req.end();
  });
}

async function withRetry(fn, times = 3) {
  let lastErr;
  for (let i = 0; i < times; i++) {
    try { return await fn(); }
    catch (e) {
      lastErr = e;
      await new Promise((r) => setTimeout(r, 200 * Math.pow(2, i))); // 200ms, 400ms, 800ms
    }
  }
  throw lastErr;
}

async function lineReply(accessToken, replyToken, messages) {
  return withRetry(() =>
    httpsJson({
      path: '/v2/bot/message/reply',
      method: 'POST',
      headers: { Authorization: `Bearer ${accessToken}` },
      body: { replyToken, messages },
    })
  );
}

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(200).send('OK'); // กัน 405
  res.status(200).send('OK'); // ตอบ LINE ทันที

  try {
    const ACCESS_TOKEN = process.env.LINE_CHANNEL_ACCESS_TOKEN;
    const SECRET = process.env.LINE_CHANNEL_SECRET;
    if (!ACCESS_TOKEN || !SECRET) {
      console.warn('LINE env missing; skip processing');
      return;
    }

    const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
    const events = Array.isArray(body.events) ? body.events : [];

    for (const ev of events) {
      if (ev.type === 'message' && ev.message?.type === 'text' && ev.replyToken) {
        await lineReply(ACCESS_TOKEN, ev.replyToken, [
          { type: 'text', text: `รับแล้ว: ${ev.message.text}` },
        ]);
      }
    }
  } catch (err) {
    console.error('Webhook handler error:', err);
  }
}
