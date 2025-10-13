import type { VercelRequest, VercelResponse } from '@vercel/node';

export default async function handler(req: VercelRequest, res: VercelResponse) {
  // Log for debugging
  const chunks: Buffer[] = [];
  req.on('data', (c) => chunks.push(c));
  await new Promise<void>((r) => req.on('end', () => r()));
  const body = Buffer.concat(chunks).toString('utf-8');

  console.log('[LINE webhook]', req.method, req.headers, body || '(empty)');

  // Always return 200 so LINE "Verify" passes
  return res.status(200).json({ status: 'ok' });
}
