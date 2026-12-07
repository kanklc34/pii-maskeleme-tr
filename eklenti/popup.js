'use strict';
// Açılır pencere: ayarlar (chrome.storage.local) ve canlı deneme alanı.
const { maskele } = globalThis.PiiMaske;

const VARSAYILAN = { etkin: true, mod: 'baglam', toplam: 0 };
const ORNEK =
  'Sipariş no 12345678901 hazır, kargo yarın çıkıyor. ' +
  'Bana 0532 123 45 67 ya da ali.veli@example.com adresinden ulaşın. T.C. kimlik no: 10000000146.';

const el = (id) => document.getElementById(id);
let mod = VARSAYILAN.mod;

function denemeyiGuncelle() {
  el('cikti').textContent = maskele(el('deneme').value, mod);
}

function etkinMetniniGuncelle() {
  el('etkinMetin').textContent = el('etkin').checked ? 'Açık' : 'Kapalı';
}

chrome.storage.local.get(VARSAYILAN, (v) => {
  el('etkin').checked = v.etkin;
  mod = v.mod;
  document.querySelector(`input[name="mod"][value="${mod}"]`).checked = true;
  el('toplam').textContent = String(v.toplam);
  etkinMetniniGuncelle();
  denemeyiGuncelle();
});

chrome.storage.onChanged.addListener((degisim, alan) => {
  if (alan === 'local' && degisim.toplam) el('toplam').textContent = String(degisim.toplam.newValue);
});

el('etkin').addEventListener('change', () => {
  chrome.storage.local.set({ etkin: el('etkin').checked });
  etkinMetniniGuncelle();
});

for (const r of document.querySelectorAll('input[name="mod"]')) {
  r.addEventListener('change', () => {
    mod = r.value;
    chrome.storage.local.set({ mod });
    denemeyiGuncelle();
  });
}

el('deneme').addEventListener('input', denemeyiGuncelle);
el('ornek').addEventListener('click', () => {
  el('deneme').value = ORNEK;
  denemeyiGuncelle();
  el('deneme').focus();
});
