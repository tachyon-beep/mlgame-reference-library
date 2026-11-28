/** ENGINE REVIEW — all World-power Drive texts map to a canonical compulsory event. Run: npx tsx review2/repros/engine-drives.ts */
import { CardDatabase } from '../../packages/data/src/index.ts';
import { driveTriggerFor } from '../../packages/engine/src/compulsory.ts';
const db = CardDatabase.load();
let bad = 0;
for (const c of db.cardsByFamily('worldPower')) {
  const t = driveTriggerFor(String((c as any).drive ?? ''));
  if (!t) { console.log('UNMAPPED', c.id, JSON.stringify((c as any).drive)); bad++; }
  else console.log(c.id, '->', t);
}
console.log('powers', db.cardsByFamily('worldPower').length, 'unmapped', bad);
