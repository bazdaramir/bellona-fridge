import type Content from './content.fa.json';
import { mark } from './mark.ts';
type C = typeof Content;
const fa = (n: number | string) => String(n).replace(/\d/g, (d) => '۰۱۲۳۴۵۶۷۸۹'[+d]);
const nb = (s: string) => s.replace(/ (\S+)$/, '\u00a0$1');
const still = (name: string, alt: string, cls = '', lazy = true) => `<picture class="${cls}"><source media="(max-aspect-ratio: 1/1)" srcset="/stills/${name}-mobile.avif" type="image/avif"><source media="(max-aspect-ratio: 1/1)" srcset="/stills/${name}-mobile.webp" type="image/webp"><source srcset="/stills/${name}-desktop.avif" type="image/avif"><img src="/stills/${name}-desktop.webp" alt="${alt}" ${lazy ? 'loading="lazy"' : 'fetchpriority="high"'} decoding="async" draggable="false"></picture>`;
const logo = (w = 12) => mark('BELLONA', w, 12);
/** A small line drawing of the machine; the part that the button moves is filled. */
const PART: Record<string, string> = { doors: 'M2.5 2.5h9.5v17H2.5zM12 2.5h9.5v17H12z', drawer: 'M2.5 19.5h19v8h-19z', ice: 'M4.8 6.5h4.4v8H4.8z', inside: 'M5 5h14v3.4H5zM5 10h14v3.4H5zM5 15h14v2.6H5zM5 21.6h14v3.6H5zM5 29.4h14v3.6H5z' };
const icon = (k: string) => `<svg class="ico" viewBox="0 0 24 38" width="24" height="38" aria-hidden="true"><path class="part" d="${PART[k]}"/><path d="M2.5 2.5h19v33h-19zM12 2.5v17M2.5 19.5h19M2.5 27.5h19"/></svg>`;
const sample = (s: string) => `<small class="sample">${s}</small>`;

export function page(c: C) {
  const { film: f, machine: m } = c;
  return `
<a class="skip-link" href="#machine">${f.skip}</a>
<header id="head">
  <button id="menu-open" type="button" aria-haspopup="dialog" aria-controls="menu"><i aria-hidden="true"></i><span>${c.nav.menu}</span></button>
  <a class="logo" href="#top" aria-label="${c.nav.home}">${logo()}</a>
  <nav aria-label="${c.nav.label}">${c.nav.items.map(([t, h]) => `<a href="${h}">${t}</a>`).join('')}</nav>
  <button id="sound" type="button" aria-pressed="false" aria-label="${c.nav.sound}"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M4 9.5v5h3.4L12 18.5v-13L7.4 9.5z"/><path class="on" d="M15.2 9.2a4 4 0 0 1 0 5.6M17.8 6.8a7.4 7.4 0 0 1 0 10.4"/><path class="off" d="m15.5 9.5 5 5m0-5-5 5"/></svg></button>
  <a class="cta" href="#order">${c.nav.order}</a>
</header>
<main id="top">
<section id="film" aria-label="${f.alt}">
  <div class="stick">
    <div class="poster">${still('film0', '', '', false)}</div>
    <canvas id="film-canvas" aria-hidden="true"></canvas>
    <div class="shade" aria-hidden="true"></div>
    <h1 id="mark" aria-label="${c.brand}">${mark('BELLONA', 5, 8)}</h1>
    ${f.beats.map((b) => { const one = 'say' in b, brand = b.id === 'brand'; return `<div class="beat b-${b.id}" data-from="${b.from}" data-to="${b.to}"><p class="${brand ? 'lead' : b.id === 'night' ? 'huge' : 'big'}"${one ? ` role="img" aria-label="${b.say}"` : ''}>${one ? mark(b.text, 6, 9) : nb(brand ? f.lead : b.text)}</p>${'button' in b && b.button ? `<a class="btn" href="#machine">${b.button}</a>` : ''}</div>`; }).join('')}
    <svg id="lines" aria-hidden="true"></svg>
    <ul id="labels" aria-label="${c.brand}">${Object.entries(f.labels.items).map(([k, t]) => `<li data-k="${k}">${t}</li>`).join('')}</ul>
    <div class="stills" aria-hidden="true"></div>
    <div class="film-ctl" id="film-ctl"><button id="play" type="button"><i aria-hidden="true"></i><span>${f.play}</span></button><a class="skip" href="#machine">${f.skip}</a></div>
    <div id="chap" role="group" aria-label="${f.chapters}">${f.chapter.map(([p, t]) => `<button type="button" data-p="${p}">${t}</button>`).join('')}</div>
  </div>
</section>

<section id="machine" aria-labelledby="m-title">
  <div class="stage" id="stage" role="group" aria-label="${m.stage}">
    <canvas id="m-canvas" aria-hidden="true"></canvas><canvas id="m-mist" aria-hidden="true"></canvas>
    <div id="disp"><output id="deg" aria-live="off"><b>۴</b><i>${m.degree}</i></output><span id="alarm" role="alert"></span></div>
    <div id="dial" role="slider" tabindex="0" aria-label="${m.temp}" aria-valuemin="1" aria-valuemax="8" aria-valuenow="4" aria-valuetext="۴ ${m.degree}" aria-orientation="vertical"><svg viewBox="0 0 12 28" aria-hidden="true"><path d="m2 7 4-5 4 5M2 21l4 5 4-5"/></svg></div>
    <span id="ping" aria-hidden="true"></span>
  </div>
  <div class="panel">
    <h2 id="m-title" class="big">${m.title}</h2>
    <p>${m.hint}</p>
    <div class="ctl">
      <button type="button" data-act="doors" aria-pressed="false"><span>${m.doorsOpen}</span>${icon('doors')}</button>
      <button type="button" data-act="drawer" aria-pressed="false"><span>${m.drawerOpen}</span>${icon('drawer')}</button>
      <button type="button" data-act="ice" aria-pressed="false"><span>${m.ice}</span>${icon('ice')}</button>
      <button type="button" data-act="inside" aria-pressed="false"><span>${m.inside}</span>${icon('inside')}</button>
      <span class="temp"><button type="button" data-t="-1" aria-label="${m.colder}">−</button><span id="t-out">۴ ${m.degree}</span><button type="button" data-t="1" aria-label="${m.warmer}">+</button></span>
    </div>
    <p id="say" class="vh" role="status"></p>
  </div>
</section>

${c.strengths.map((s, i) => `<section class="strength s-${s.id}"><div class="pin">${still('s-' + s.id, s.alt)}</div><h2 class="big ${i === 1 ? 'low' : ''}">${nb(s.text)}</h2></section>`).join('')}

<section id="spin" aria-labelledby="s-title">
  <h2 id="s-title" class="big">${c.spin.title}</h2>
  <div class="turn" id="turn" role="slider" tabindex="0" aria-label="${c.spin.label}" aria-valuemin="0" aria-valuemax="355" aria-valuenow="0" aria-valuetext="۰ ${c.spin.value}"><canvas width="1120" height="1400" aria-hidden="true"></canvas></div>
  <p class="hint">${c.spin.hint}</p>
</section>

<section id="finish" aria-labelledby="f-title">
  <div class="fin" id="fin">${c.finish.items.map(([k, t], i) => still('fin-' + k, i ? '' : `${c.finish.alt} ${t}`, 'f-' + k)).join('')}</div>
  <div class="panel">
    <h2 id="f-title" class="big">${c.finish.title}</h2><p>${c.finish.hint}</p>
    <fieldset><legend class="vh">${c.finish.legend}</legend>${c.finish.items.map(([k, t], i) => `<label class="sw ${k}"><input type="radio" name="finish" value="${k}" ${i ? '' : 'checked'}><span></span>${t}</label>`).join('')}</fieldset>
    <button class="line-btn" type="button" data-order>${c.finish.order}</button>
  </div>
</section>

<section id="fit" aria-labelledby="fit-title">
  <div class="col"><h2 id="fit-title" class="big">${c.fit.title}</h2><p>${c.fit.lead}</p>
    <form id="fit-form" novalidate>${(['w', 'h', 'd'] as const).map((k) => `<label>${c.fit[k]}<span><input inputmode="decimal" id="fit-${k}" value="${fa({ w: 104, h: 190, d: 80 }[k])}" autocomplete="off" aria-describedby="fit-msg"><i>${c.fit.unit}</i></span></label>`).join('')}</form>
    <div id="fit-msg" role="status"></div><p class="fine">${c.fit.rule}</p></div>
  <div class="draw"><svg id="fit-svg" viewBox="0 0 900 560" role="img" aria-labelledby="fit-title"></svg></div>
</section>

<section id="specs" aria-labelledby="sp-title"><h2 id="sp-title" class="big">${c.specs.title}</h2>
  <dl class="dims">${c.specs.rows.slice(0, 3).map(([a, b]) => `<div><dt>${a}</dt><dd>${String(b).replace(/ (.+)$/, '<small> $1</small>')}</dd></div>`).join('')}</dl>
  <table>${c.specs.rows.slice(3).map(([a, b, s]) => `<tr><th scope="row">${a}</th><td>${b}${s ? sample(c.specs.sample) : ''}</td></tr>`).join('')}</table><p class="fine">${c.specs.note}</p></section>

<section id="family" aria-labelledby="fam-title"><div class="wide">${still('family', c.family.alt)}<ul>${c.family.items.map((t) => `<li><b>${t}</b><span>${c.family.soon}</span></li>`).join('')}</ul></div><h2 id="fam-title" class="big">${c.family.title}</h2></section>

<section id="service" aria-labelledby="sv-title"><h2 id="sv-title" class="big">${c.service.title}</h2>
  <div class="acc">${c.service.items.map(([q, a, s], i) => `<div><h3><button type="button" aria-expanded="false" aria-controls="a${i}" id="q${i}">${q}${s ? sample(c.service.sample) : ''}<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10h14"/><path class="v" d="M10 3v14"/></svg></button></h3><div class="ans" id="a${i}" role="region" aria-labelledby="q${i}" inert><p>${a}</p></div></div>`).join('')}</div></section>

<section id="order" aria-labelledby="o-title"><div><h2 id="o-title" class="big">${c.order.title}</h2><p>${c.order.lead}</p></div><button class="btn" type="button" id="order-open">${c.order.open}</button></section>

<section id="end"><div class="pin">${still('night', c.end.alt)}</div><p class="huge">${nb(c.end.text)}</p><footer><a class="logo" href="#top" aria-label="${c.nav.home}">${logo(10)}</a><p>${c.end.footer}</p></footer></section>
</main>

<dialog id="menu" aria-label="${c.nav.label}"><div class="mbar"><button type="button" id="menu-close"><i aria-hidden="true"></i><span>${c.nav.close}</span></button></div>
  <ul>${c.nav.all.map(([t, h]) => `<li><a href="${h}">${t}</a></li>`).join('')}</ul></dialog>

<dialog id="flow" aria-labelledby="flow-q"><form novalidate>
  <div class="bar"><span id="flow-step"></span><button type="button" id="flow-close">${c.order.close}</button></div><progress max="5" value="1" aria-hidden="true"></progress>
  <h2 id="flow-q" class="big" tabindex="-1"></h2>
  <div class="st" data-s="0"><div class="pick">${c.finish.items.map(([k, t], i) => `<label class="sw ${k}"><input type="radio" name="o-finish" value="${k}" ${i ? '' : 'checked'}><span></span>${t}</label>`).join('')}</div></div>
  <div class="st" data-s="1"><label class="fld">${c.order.city}<input id="o-city" autocomplete="address-level2" aria-describedby="e-city"></label><p class="err" id="e-city" role="alert"></p></div>
  <div class="st" data-s="2"><label class="fld">${c.order.name}<input id="o-name" autocomplete="name" aria-describedby="e-name"></label><p class="err" id="e-name" role="alert"></p><label class="fld">${c.order.mobile}<input id="o-mobile" type="tel" inputmode="tel" autocomplete="tel" dir="ltr" aria-describedby="e-mobile"></label><p class="err" id="e-mobile" role="alert"></p></div>
  <div class="st" data-s="3"><dl id="o-review"></dl></div>
  <div class="st" data-s="4"><p class="done">${c.order.done}</p></div>
  <div class="go"><button class="btn" type="submit" id="flow-next">${c.order.next}</button><button type="button" id="flow-back">${c.order.back}</button></div>
</form></dialog>`;
}
