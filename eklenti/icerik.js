/*
 * icerik.js: sayfaya yerleşen betik.
 * Kullanıcı bir yapay zekâ sohbet sayfasına metin yapıştırdığında, panodaki metinde telefon,
 * T.C. kimlik no veya e-posta varsa bunları [ETIKET] ile değiştirip yapıştırır.
 * Orijinal metin sayfaya hiç ulaşmaz. Ağ isteği yapılmaz; ayarlar ve sayaç yalnızca bu tarayıcıda tutulur.
 *
 * Metinde kişisel veri yoksa yapıştırmaya dokunulmaz (biçimli yapıştırma, görseller vb. aynen çalışır).
 */
(function () {
  'use strict';
  if (window.__piiMaskeYuklendi) return;
  window.__piiMaskeYuklendi = true;

  const { bul, say } = globalThis.PiiMaske;
  const VARSAYILAN = { etkin: true, mod: 'baglam' };
  const ETIKET_AD = { TELEFON: 'telefon', TC_KIMLIK: 'T.C. kimlik', E_POSTA: 'e-posta' };

  let ayar = Object.assign({}, VARSAYILAN);
  let kendiOlay = false; // kendi gönderdiğimiz yapıştırma olayını yeniden işlememek için

  // ---------------------------------------------------------------------------
  // Ayarlar
  // ---------------------------------------------------------------------------
  try {
    chrome.storage.local.get(VARSAYILAN, (v) => {
      if (!chrome.runtime.lastError && v) ayar = Object.assign({}, VARSAYILAN, v);
    });
    chrome.storage.onChanged.addListener((degisim, alan) => {
      if (alan !== 'local') return;
      if (degisim.etkin) ayar.etkin = degisim.etkin.newValue;
      if (degisim.mod) ayar.mod = degisim.mod.newValue;
    });
  } catch (_) {
    // Eklenti yeniden yüklendiyse bağlam geçersiz olabilir; varsayılan ayarlarla devam edilir.
  }

  // ---------------------------------------------------------------------------
  // Yapıştırma
  // ---------------------------------------------------------------------------
  function yapistirmaOlayi(olay) {
    if (kendiOlay || !ayar.etkin) return;
    const pano = olay.clipboardData;
    if (!pano) return;
    const metin = pano.getData('text/plain');
    if (!metin) return;

    let eslesmeler;
    try {
      eslesmeler = bul(metin, ayar.mod);
    } catch (_) {
      return; // hata olursa yapıştırmayı engelleme
    }
    if (eslesmeler.length === 0) return; // kişisel veri yok: sayfaya karışma

    let maskeli = '';
    let onceki = 0;
    for (const e of eslesmeler) {
      maskeli += metin.slice(onceki, e.baslangic) + `[${e.etiket}]`;
      onceki = e.bitis;
    }
    maskeli += metin.slice(onceki);

    olay.preventDefault();
    olay.stopImmediatePropagation();

    const yol = typeof olay.composedPath === 'function' ? olay.composedPath() : [];
    const hedef = (yol[0] instanceof Element ? yol[0] : olay.target) || document.activeElement;
    ekle(hedef, maskeli);
    bildir(eslesmeler);
    sayaciArtir(eslesmeler.length);
  }

  /** Maskeli metni hedefe yapıştırır. Önce sitenin kendi editörünün yapıştırma kodu çalışsın diye sentetik
   *  bir yapıştırma olayı gönderilir; editör olayı işlemezse (düz metin kutusu) metin doğrudan eklenir. */
  function ekle(hedef, maskeli) {
    let siteIsledi = false;
    try {
      const veri = new DataTransfer();
      veri.setData('text/plain', maskeli);
      const olay = new ClipboardEvent('paste', { clipboardData: veri, bubbles: true, cancelable: true, composed: true });
      kendiOlay = true;
      hedef.dispatchEvent(olay);
      siteIsledi = olay.defaultPrevented;
    } catch (_) {
      siteIsledi = false;
    } finally {
      kendiOlay = false;
    }
    if (siteIsledi) return;

    if (document.execCommand && document.execCommand('insertText', false, maskeli)) return;
    if (hedef && (hedef.tagName === 'TEXTAREA' || hedef.tagName === 'INPUT') && typeof hedef.setRangeText === 'function') {
      hedef.setRangeText(maskeli, hedef.selectionStart, hedef.selectionEnd, 'end');
      hedef.dispatchEvent(new Event('input', { bubbles: true }));
    }
  }

  document.addEventListener('paste', yapistirmaOlayi, true);

  // ---------------------------------------------------------------------------
  // Sayaç (yalnızca adet; metin saklanmaz)
  // ---------------------------------------------------------------------------
  function sayaciArtir(adet) {
    try {
      chrome.storage.local.get({ toplam: 0 }, (v) => {
        if (chrome.runtime.lastError) return;
        chrome.storage.local.set({ toplam: (v.toplam || 0) + adet });
      });
    } catch (_) { /* önemsiz */ }
  }

  // ---------------------------------------------------------------------------
  // Bildirim (shadow DOM: sayfanın stilleri karışmaz)
  // ---------------------------------------------------------------------------
  let bildirimKutusu = null;
  let bildirimZamanlayici = null;

  function bildir(eslesmeler) {
    const sayim = say(eslesmeler);
    const ayrinti = Object.keys(sayim).map((k) => `${sayim[k]} ${ETIKET_AD[k] || k}`).join(', ');
    const ileti = `${eslesmeler.length} kişisel veri maskelendi (${ayrinti})`;

    if (!bildirimKutusu) {
      const ev = document.createElement('div');
      ev.setAttribute('data-pii-maske', '');
      ev.style.cssText = 'all:initial;position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:2147483647;pointer-events:none;';
      const golge = ev.attachShadow({ mode: 'closed' });
      const stil = document.createElement('style');
      stil.textContent =
        '.k{font:500 14px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;color:#fff;background:#0f766e;' +
        'padding:10px 16px;border-radius:10px;box-shadow:0 4px 16px rgba(0,0,0,.28);display:flex;gap:8px;align-items:center;' +
        'opacity:0;transition:opacity .18s}.k.g{opacity:1}@media(prefers-reduced-motion:reduce){.k{transition:none}}';
      const kutu = document.createElement('div');
      kutu.className = 'k';
      kutu.setAttribute('role', 'status');
      kutu.setAttribute('aria-live', 'polite');
      golge.append(stil, kutu);
      (document.body || document.documentElement).appendChild(ev);
      bildirimKutusu = { ev, kutu };
    }
    if (!bildirimKutusu.ev.isConnected) (document.body || document.documentElement).appendChild(bildirimKutusu.ev);
    bildirimKutusu.kutu.textContent = `🛡️ ${ileti}`;
    bildirimKutusu.kutu.classList.add('g');
    clearTimeout(bildirimZamanlayici);
    bildirimZamanlayici = setTimeout(() => bildirimKutusu.kutu.classList.remove('g'), 4000);
  }
})();
