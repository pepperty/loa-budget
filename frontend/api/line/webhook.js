export default async function handler(req, res) {
  try {
    // ตอบ 200 กลับ LINE ทันที ไม่ว่าอะไรจะเกิดขึ้น
    if (req.method !== 'POST') {
      return res.status(200).send('OK');
    }
    res.status(200).send('OK');

    // ==== ส่วนประมวลผลหลังบ้าน (ไม่กระทบการตอบ 200) ====
    const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
    const events = Array.isArray(body.events) ? body.events : [];

    const ACCESS_TOKEN = process.env.LINE_CHANNEL_ACCESS_TOKEN;
    const CHANNEL_SECRET = process.env.LINE_CHANNEL_SECRET;

    // ถ้ายังไม่ตั้ง env ก็ log ไว้เฉยๆ จะไม่ล้ม
    if (!ACCESS_TOKEN || !CHANNEL_SECRET) {
      console.warn('LINE env not set; skip processing');
      return;
    }

    // (ออปชัน) ตรวจลายเซ็นแบบปลอดภัยและไม่ให้ล้ม
    try {
      const signature = req.headers['x-line-signature'];
      if (signature) {
        const crypto = await import('crypto'); // ใช้ built-in, ไม่ต้องลง node-fetch ใดๆ
        const raw = typeof req.body === 'string' ? req.body : JSON.stringify(body);
        const hmac = crypto.createHmac('sha256', CHANNEL_SECRET).update(raw).digest('base64');
        if (hmac !== signature) {
          console.warn('Invalid LINE signature');
          return;
        }
      }
    } catch (e) {
      console.error('Signature verify error:', e);
      // ไม่ throw ต่อ เพื่อไม่ให้ฟังก์ชันล้ม
    }

    // ตัวอย่าง reply echo
    for (const ev of events) {
      if (ev.type === 'message' && ev.message?.type === 'text') {
        await fetch('https://api.line.me/v2/bot/message/reply', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${ACCESS_TOKEN}`,
          },
          body: JSON.stringify({
            replyToken: ev.replyToken,
            messages: [{ type: 'text', text: `รับแล้ว: ${ev.message.text}` }],
          }),
        });
      }
    }
  } catch (err) {
    console.error('Webhook handler error:', err);
    // ตรงนี้จะไม่ส่งผลต่อ response แล้ว เพราะเราส่ง 200 ไปก่อนแล้ว
  }
}
