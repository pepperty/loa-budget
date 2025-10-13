import type { VercelRequest, VercelResponse } from '@vercel/node';
import crypto from 'crypto';
import getRawBody from 'raw-body';

const CHANNEL_SECRET = process.env.LINE_CHANNEL_SECRET || '';

export default async function handler(req: VercelRequest, res: VercelResponse) {
  if (req.method !== 'POST') {
    return res.status(200).json({ ok: true, method: req.method });
  }

  // IMPORTANT: ต้องใช้ raw body สำหรับตรวจลายเซ็น
  const bodyBuf = await getRawBody(req);
  const signature = (req.headers['x-line-signature'] as string) || '';

  // คำนวณลายเซ็นที่คาดหวัง
  const expected = crypto.createHmac('sha256', CHANNEL_SECRET).update(bodyBuf).digest('base64');

  // ถ้าไม่ตรง เราจะ "ignore" แต่ยังตอบ 200 เพื่อให้ Verify ผ่าน
  if (!signature || signature !== expected) {
    console.warn('[LINE] Invalid signature, ignoring event');
    return res.status(200).json({ status: 'ignored' });
  }

  // ผ่านแล้ว → parse และทำงานต่อได้
  const event = JSON.parse(bodyBuf.toString('utf-8'));
  console.log('[LINE] event:', JSON.stringify(event));
  // TODO: ตอบข้อความ/handle follow, message, postback ฯลฯ

  return res.status(200).json({ status: 'ok' });
}
