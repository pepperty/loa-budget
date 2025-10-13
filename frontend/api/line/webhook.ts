import type { VercelRequest, VercelResponse } from '@vercel/node';
import crypto from 'crypto';
import fetch from 'node-fetch';

const CHANNEL_SECRET = process.env.LINE_CHANNEL_SECRET!;
const ACCESS_TOKEN   = process.env.LINE_CHANNEL_ACCESS_TOKEN!;

function verifySignature(bodyRaw: string, signature?: string) {
  if (!signature) return false;
  const hmac = crypto.createHmac('sha256', CHANNEL_SECRET).update(bodyRaw).digest('base64');
  return hmac === signature;
}

export default async (req: VercelRequest, res: VercelResponse) => {
  if (req.method !== 'POST') return res.status(405).send('Method Not Allowed');

  const bodyRaw = typeof req.body === 'string' ? req.body : JSON.stringify(req.body);
  const signature = req.headers['x-line-signature'] as string | undefined;

  // ตอบ 200 ให้ LINE ก่อนเสมอ เพื่อไม่ให้ขึ้น 401/5xx
  res.status(200).send('OK');

  // จากนั้นค่อยประมวลผลแบบ async (ไม่บล็อคการตอบกลับ)
  if (!verifySignature(bodyRaw, signature)) {
    console.warn('Invalid signature');
    return;
  }

  const body = typeof req.body === 'string' ? JSON.parse(req.body) : req.body;
  const events = body?.events ?? [];
  for (const ev of events) {
    if (ev.type === 'message' && ev.message?.type === 'text') {
      const replyToken = ev.replyToken;
      const text = ev.message.text;

      await fetch('https://api.line.me/v2/bot/message/reply', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${ACCESS_TOKEN}`,
        },
        body: JSON.stringify({
          replyToken,
          messages: [{ type: 'text', text: `รับแล้ว: ${text}` }],
        }),
      });
    }
  }
};
