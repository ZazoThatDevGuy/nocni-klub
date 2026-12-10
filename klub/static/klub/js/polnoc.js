/*
  Gibanje na strani Polnoč. Stran deluje tudi brez tega: vse povezave in obrazci so navadni,
  tukaj je samo dodatek. Kdor ima v sistemu izklopljene animacije, dobi vse takoj in mirno.
*/
(() => {
  const mirno = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Znova sproži CSS animacijo na elementu (npr. ko se spremeni številka).
  const znova = (el, razred) => {
    el.classList.remove(razred);
    void el.offsetWidth;
    el.classList.add(razred);
  };

  /* Pojavljanje ob drsenju in prižiganje sveč na tlorisu. */
  const ciljiPojava = document.querySelectorAll('[data-pojav], [data-prizgi]');
  if ('IntersectionObserver' in window && !mirno) {
    const opazovalec = new IntersectionObserver((vnosi) => {
      for (const vnos of vnosi) {
        if (vnos.isIntersecting) {
          vnos.target.classList.add('viden');
          opazovalec.unobserve(vnos.target);
        }
      }
    }, { rootMargin: '0px 0px -8% 0px' });
    ciljiPojava.forEach((el) => opazovalec.observe(el));
  } else {
    ciljiPojava.forEach((el) => el.classList.add('viden'));
  }

  /* Ura: ko velik kazalec obstane na polnoči, začne mali šteti prave sekunde. */
  const ura = document.querySelector('.ura');
  const sekunde = document.querySelector('[data-sekunde]');
  if (ura && sekunde && !mirno) {
    let kot = null;
    const tik = () => {
      kot = kot === null ? new Date().getSeconds() * 6 : kot + 6;
      sekunde.style.transform = `rotate(${kot}deg)`;
    };
    setTimeout(() => {
      tik();
      ura.classList.add('tece');
      setInterval(tik, 1000);
    }, 2300);
  }

  /* Odštevanje do naslednjega večera, s pravimi slovenskimi končnicami. */
  const oblike = {
    dan: ['dan', 'dneva', 'dnevi', 'dni'],
    ura: ['ura', 'uri', 'ure', 'ur'],
    minuta: ['minuta', 'minuti', 'minute', 'minut'],
    sekunda: ['sekunda', 'sekundi', 'sekunde', 'sekund'],
  };
  const sklon = (n, beseda) => {
    const ostanek = n % 100;
    const i = ostanek === 1 ? 0 : ostanek === 2 ? 1 : ostanek === 3 || ostanek === 4 ? 2 : 3;
    return oblike[beseda][i];
  };

  document.querySelectorAll('[data-odstevanje]').forEach((el) => {
    const cilj = new Date(el.dataset.odstevanje).getTime();
    if (Number.isNaN(cilj)) return;

    const enote = [['dan', 86400], ['ura', 3600], ['minuta', 60], ['sekunda', 1]];
    el.textContent = '';
    const celice = enote.map(() => {
      const enota = document.createElement('span');
      enota.className = 'enota';
      enota.append(document.createElement('b'), document.createElement('small'));
      el.append(enota);
      return enota;
    });

    const osvezi = () => {
      let ostane = Math.max(0, Math.floor((cilj - Date.now()) / 1000));
      if (ostane === 0) {
        el.textContent = 'Večer se je začel.';
        return false;
      }
      enote.forEach(([beseda, sekund], i) => {
        const n = Math.floor(ostane / sekund);
        ostane -= n * sekund;
        const [stevilka, napis] = celice[i].children;
        if (stevilka.textContent !== String(n)) {
          stevilka.textContent = n;
          if (!mirno) znova(stevilka, 'tik');
        }
        napis.textContent = sklon(n, beseda);
        celice[i].hidden = i === 0 && n === 0;
      });
      return true;
    };

    if (osvezi()) {
      const odstevalnik = setInterval(() => {
        if (!osvezi()) clearInterval(odstevalnik);
      }, 1000);
    }
  });

  /* Predogled vstopnice: med izpolnjevanjem obrazca se vstopnica sproti spreminja.
     Vsak gost je ena luč. Če je gostov več kot sedežev, odvečne luči zasvetijo rdeče. */
  document.querySelectorAll('form[data-predogled]').forEach((obrazec) => {
    const cilj = document.getElementById(obrazec.dataset.predogled);
    const vstopnica = cilj && (cilj.matches('.vstopnica') ? cilj : cilj.querySelector('.vstopnica'));
    if (!vstopnica) return;

    const mize = new Map(
      [...document.querySelectorAll('#mize-podatki li')].map((li) => [li.dataset.pk, li.dataset])
    );
    const izbira = obrazec.querySelector('[name="miza"]');
    const gostje = obrazec.querySelector('[name="stevilo_gostov"]');
    const opomba = obrazec.querySelector('[name="opomba"]');
    const polje = (ime) => vstopnica.querySelector(`[data-polje="${ime}"]`);
    const luci = vstopnica.querySelector('.predogled__sedezi');

    const nastavi = (ime, besedilo) => {
      const el = polje(ime);
      if (el && el.textContent !== besedilo) el.textContent = besedilo;
    };

    let prvic = true;
    const posodobi = () => {
      const miza = izbira ? mize.get(izbira.value) : null;
      const n = Math.max(0, parseInt(gostje?.value, 10) || 0);
      const sedezev = miza ? parseInt(miza.sedezi, 10) : 0;

      nastavi('miza', miza ? miza.oznaka : 'še ni izbrana');
      nastavi('gostje', n ? String(n) : '0');
      if (opomba) nastavi('opomba', opomba.value.trim() || 'brez opombe');

      if (luci) {
        const vseh = Math.min(Math.max(sedezev, n), 24);
        luci.replaceChildren(...Array.from({ length: vseh }, (_, i) => {
          const luc = document.createElement('span');
          luc.className = 'luc';
          if (i < n) luc.classList.add(i < sedezev || !sedezev ? 'prizgana' : 'odvec');
          return luc;
        }));
      }

      if (!prvic && !mirno) znova(vstopnica, 'utrip');
      prvic = false;
    };

    obrazec.addEventListener('input', posodobi);
    obrazec.addEventListener('change', posodobi);
    posodobi();
  });

  /* Nova rezervacija: vstopnica s kodo iz obvestila pride na stran z animacijo. */
  document.querySelectorAll('.sporocilo').forEach((sporocilo) => {
    const najdeno = sporocilo.textContent.match(/Koda za vhod: ([A-Z0-9]{6})/);
    const vstopnica = najdeno && document.querySelector(`.vstopnica[data-koda="${najdeno[1]}"]`);
    if (vstopnica) {
      vstopnica.classList.add('nova');
      vstopnica.scrollIntoView({ block: 'center', behavior: mirno ? 'auto' : 'smooth' });
    }
  });

  /* Preklic: vstopnica najprej ugasne in odplava, šele potem gre obrazec na strežnik. */
  document.querySelectorAll('form[data-preklic]').forEach((obrazec) => {
    obrazec.addEventListener('submit', (dogodek) => {
      const vnos = obrazec.closest('[data-odhod]');
      if (mirno || !vnos || obrazec.dataset.poslano) return;
      dogodek.preventDefault();
      obrazec.dataset.poslano = '1';
      vnos.classList.add('odhaja');
      setTimeout(() => obrazec.submit(), 480);
    });
  });

  /* Gumb med pošiljanjem obrazca. */
  document.querySelectorAll('form').forEach((obrazec) => {
    obrazec.addEventListener('submit', (dogodek) => {
      const gumb = dogodek.submitter;
      if (gumb && gumb.classList.contains('gumb') && !mirno) gumb.classList.add('poslano');
    });
  });

  /* Obvestila: gumb za zapiranje. Navadna se zaprejo sama, obvestila s kodo in napake ostanejo. */
  document.querySelectorAll('.sporocilo').forEach((sporocilo, i) => {
    const zapri = document.createElement('button');
    zapri.type = 'button';
    zapri.className = 'sporocilo__zapri';
    zapri.setAttribute('aria-label', 'Zapri obvestilo');
    zapri.textContent = '×';

    const odstrani = () => {
      if (mirno) return sporocilo.remove();
      sporocilo.classList.add('odhaja');
      setTimeout(() => sporocilo.remove(), 400);
    };
    zapri.addEventListener('click', odstrani);
    sporocilo.append(zapri);

    const samodejno = sporocilo.classList.contains('sporocilo--success')
      && !/Koda za vhod/.test(sporocilo.textContent);
    if (samodejno) {
      sporocilo.classList.add('samodejno');
      setTimeout(odstrani, 7000 + i * 400);
    }
  });

  /* Vhod: šest celic kaže vpisano kodo, vsak nov znak v celico rahlo pade. */
  document.querySelectorAll('.kodno-polje').forEach((ovoj) => {
    const vnos = ovoj.querySelector('input');
    const celice = ovoj.querySelectorAll('.celica');
    const prikazi = () => {
      const vrednost = vnos.value.toUpperCase().replace(/\s/g, '');
      celice.forEach((celica, i) => {
        const znak = vrednost[i] || '';
        if (celica.textContent !== znak) {
          celica.textContent = znak;
          if (znak && !mirno) znova(celica, 'vpis');
        }
        celica.classList.toggle('trenutna', i === Math.min(vrednost.length, celice.length - 1));
      });
    };
    ['input', 'focus', 'keyup', 'click'].forEach((ime) => vnos.addEventListener(ime, prikazi));
    prikazi();
  });
})();
