import assert from 'node:assert/strict';
import test from 'node:test';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const RealityShare = require('../public/reality_share.js');

test('isHexColor accepts #rgb/#rrggbb, rejects junk', () => {
  assert.equal(RealityShare.isHexColor('#D4AF37'), true);
  assert.equal(RealityShare.isHexColor('#fff'), true);
  assert.equal(RealityShare.isHexColor('D4AF37'), false);
  assert.equal(RealityShare.isHexColor('#gggggg'), false);
  assert.equal(RealityShare.isHexColor('#12345'), false);
});

test('isSpeed accepts 0.2–3.0, rejects out-of-range', () => {
  assert.equal(RealityShare.isSpeed('1.2'), true);
  assert.equal(RealityShare.isSpeed('0.2'), true);
  assert.equal(RealityShare.isSpeed('3.0'), true);
  assert.equal(RealityShare.isSpeed('0.1'), false);
  assert.equal(RealityShare.isSpeed('5'), false);
  assert.equal(RealityShare.isSpeed('fast'), false);
});

test('parseThemeView reads reality+colors+speed, drops invalid', () => {
  assert.deepEqual(
    RealityShare.parseThemeView('?reality=emerald&p=%2310B981&s=%23059669&v=%23040806&speed=2.5'),
    { reality: 'emerald', p: '#10B981', s: '#059669', v: '#040806', speed: 2.5 }
  );
  assert.equal(RealityShare.parseThemeView('?reality=nope&p=red&speed=99'), null);
  assert.deepEqual(RealityShare.parseThemeView('?reality=cyan'), { reality: 'cyan' });
  assert.equal(RealityShare.parseThemeView(''), null);
});

test('buildThemeQuery round-trips through parseThemeView', () => {
  const o = { reality: 'crimson', p: '#F43F5E', s: '#BE123C', v: '#0A0406', speed: 0.8 };
  assert.deepEqual(RealityShare.parseThemeView(RealityShare.buildThemeQuery(o)), o);
});

test('buildThemeQuery drops invalid values silently', () => {
  assert.equal(RealityShare.buildThemeQuery({ reality: 'nope', p: 'red', speed: 'fast' }), '');
  assert.ok(RealityShare.buildThemeQuery({ reality: 'gold' }).includes('reality=gold'));
});
