// JavaScript sürümü (maske.js), Python sürümünün (pii_maske) ürettiği beklenen çıktılarla karşılaştırılır.
// Çalıştırma (proje kökünden):  node --test eklenti/test
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { bul, maskele, tcknGecerli, TC_MODLARI } = require('../maske.js');

const veri = JSON.parse(fs.readFileSync(path.join(__dirname, 'esdeger_veri.json'), 'utf8'));

for (const grup of ['ozel_set', 'kenar', 'fuzz']) {
  test(`Python ile aynı maskeli çıktı: ${grup}`, () => {
    const kayitlar = veri.kayitlar.filter((k) => k.grup === grup);
    assert.ok(kayitlar.length > 0);
    const farklar = [];
    for (const k of kayitlar) {
      for (const mod of TC_MODLARI) {
        const bekle = k.beklenen[mod];
        const gelen = maskele(k.metin, mod);
        if (gelen !== bekle.maskeli) farklar.push({ mod, metin: k.metin, bekle: bekle.maskeli, gelen });
        if (bekle.bulunan) {
          const bulunan = bul(k.metin, mod).map((e) => [e.etiket, e.metin]);
          if (JSON.stringify(bulunan) !== JSON.stringify(bekle.bulunan)) {
            farklar.push({ mod, metin: k.metin, bekleBulunan: bekle.bulunan, gelenBulunan: bulunan });
          }
        }
      }
    }
    assert.deepEqual(farklar.slice(0, 5), [], `${farklar.length} fark var`);
  });
}

test('sağlama toplamı: örnekler', () => {
  assert.equal(tcknGecerli('10000000146'), true);
  assert.equal(tcknGecerli('11111111110'), true);
  assert.equal(tcknGecerli('12345678901'), false);
  assert.equal(tcknGecerli('02345678901'), false);
  assert.equal(tcknGecerli('1234567890'), false);
});

test('demodaki örnekler', () => {
  assert.equal(maskele('0532 123 45 67 numarasına gönderdi.'), '[TELEFON] numarasına gönderdi.');
  assert.equal(maskele('Sipariş no 12345678901 oluşturuldu.'), 'Sipariş no 12345678901 oluşturuldu.');
  assert.equal(maskele('Sipariş no 12345678901 oluşturuldu.', 'bicim'), 'Sipariş no [TC_KIMLIK] oluşturuldu.');
  assert.equal(maskele('TC kimlik no: 12345678901 girildi.'), 'TC kimlik no: [TC_KIMLIK] girildi.');
  assert.equal(maskele('TC kimlik no: 12345678901 girildi.', 'saglama'), 'TC kimlik no: 12345678901 girildi.');
  assert.equal(maskele('05321234567@mail.com adresine yaz.'), '[E_POSTA] adresine yaz.');
});

test('geçersiz mod hata verir', () => {
  assert.throws(() => bul('x', 'yanlis'));
});
