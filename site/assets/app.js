/* Unicorn Factory Lisboa — Redesign Proposal v1.1 JS
   Zero cookies · Zero trackers · WCAG 2.2 AA interactive controls · Escape/Focus management */
(() => {
  const root = document.documentElement;
  const safeGet = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
  const safeSet = (k, v) => { try { localStorage.setItem(k, v); } catch {} };

  // 1. Theme toggle (prefers-color-scheme default + optional localStorage persistence)
  const themeBtn = document.querySelector('[data-theme-toggle]');
  let theme = safeGet('ufl_theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  const applyTheme = (t, persist = false) => {
    theme = t;
    root.setAttribute('data-theme', t);
    if (persist) safeSet('ufl_theme', t);
    if (themeBtn) {
      themeBtn.textContent = t === 'dark' ? 'LIGHT' : 'DARK';
      themeBtn.setAttribute('aria-pressed', String(t === 'dark'));
      themeBtn.setAttribute('aria-label', `Switch to ${t === 'dark' ? 'light' : 'dark'} color theme`);
    }
  };
  applyTheme(theme, false);
  themeBtn?.addEventListener('click', () => applyTheme(theme === 'dark' ? 'light' : 'dark', true));

  // 2. Mobile navigation drawer with Escape key, outside-click & focus return
  const menuBtn = document.querySelector('[data-menu-toggle]');
  const nav = document.getElementById('primary-nav');
  const closeNav = (restoreFocus = false) => {
    if (!nav || !menuBtn || !nav.classList.contains('is-open')) return;
    nav.classList.remove('is-open');
    menuBtn.setAttribute('aria-expanded', 'false');
    menuBtn.textContent = 'MENU';
    if (restoreFocus) menuBtn.focus();
  };
  menuBtn?.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.textContent = open ? 'CLOSE' : 'MENU';
    if (open) nav.querySelector('a')?.focus();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeNav(true);
  });
  document.addEventListener('click', (e) => {
    if (nav?.classList.contains('is-open') && !nav.contains(e.target) && e.target !== menuBtn) {
      closeNav(false);
    }
  });

  // 3. Working EN / PT Language Switcher with persistence & dynamic content translation
  const langBtn = document.querySelector('[data-lang-toggle]');
  let lang = safeGet('ufl_lang') === 'pt' ? 'pt' : 'en';
  let activeStage = 'idea';

  const i18n = {
    pt: {
      hero_eyebrow: 'Proposta Independente de Redesign · Lisboa, Portugal',
      hero_h1_pre: 'Apoiamos fundadores a ',
      hero_h1_mid: 'CRIAR, ESCALAR',
      hero_h1_post: ' e tornar-se GLOBAIS.',
      hero_h1_aria: 'Apoiamos fundadores a criar, escalar e tornar-se globais.',
      hero_lead: 'Da primeira ideia à expansão internacional — incubação sem equity, programas setoriais, seis hubs de inovação e uma comunidade de mais de 1.000 startups em Lisboa.',
      cta_programs: 'Explorar Programas Ativos',
      cta_audit: 'Ler Auditoria (4 Modelos)',
      nav_programs: 'Programas',
      nav_hubs: 'Hubs',
      nav_startups: 'Startups',
      nav_lisbon: 'Porquê Lisboa?',
      nav_events: 'Eventos',
      nav_audit: 'Auditoria',
      rec_label: 'PROGRAMA RECOMENDADO',
      showing_tpl: 'A mostrar {v} de {t} startups em destaque'
    },
    en: {
      hero_eyebrow: 'Independent Redesign Proposal · Lisbon, Portugal',
      hero_h1_pre: 'We support founders to ',
      hero_h1_mid: 'START, SCALE',
      hero_h1_post: ' and become GLOBAL.',
      hero_h1_aria: 'We support founders to start, scale and become global.',
      hero_lead: 'From first idea to international expansion — zero-equity incubation, sector acceleration, six specialized innovation hubs, and a community of 1,000+ startups in Lisbon.',
      cta_programs: 'Explore Active Programs',
      cta_audit: 'Read 4-Model Audit',
      nav_programs: 'Programs',
      nav_hubs: 'Innovation Hubs',
      nav_startups: 'Startups',
      nav_lisbon: 'Why Lisbon?',
      nav_events: 'Events',
      nav_audit: 'Audit & Scores',
      rec_label: 'RECOMMENDED TRACK',
      showing_tpl: 'Showing {v} of {t} featured startups'
    }
  };

  const paths = {
    en: {
      idea: { title: 'Incubation Program (Pre-Seed to Seed)', desc: 'Founder-driven mentorship, Lisbon workspace access, investor introductions, and €0 equity taken.', href: '/programs/#incubation', cta: 'View Incubation Program' },
      scale: { title: 'Global ScalingUp (6 Months · 4 Ecosystems)', desc: 'Scale across Europe, MENA, the US, and Brazil in one cohort built for post-seed & Series A founders.', href: '/programs/#scaling-up', cta: 'View Global ScalingUp' },
      sector: { title: 'Thematic & Corporate Pilots (Carbon 0 · FoodTech · Health)', desc: 'Co-create live pilots with Turismo de Portugal, Delta, Jerónimo Martins, Brisa, AstraZeneca & the City of Lisbon.', href: '/programs/#thematic', cta: 'Browse Sector Programs' },
      relocate: { title: 'Soft Landing & Why Lisbon Guide', desc: 'Three-day soft-landing immersion covering visas, tax, EU grants, hiring, and 1:1 ecosystem introductions.', href: '/why-lisbon/', cta: 'Explore Soft Landing' },
      hub: { title: 'Specialized Innovation Hubs (6 Sector Communities)', desc: 'Join AIhub, Greenhub, Healthhub, Engineers Hub, Gaminghub, or Beato Innovation District from anywhere.', href: '/hubs/', cta: 'Compare 6 Hubs' }
    },
    pt: {
      idea: { title: 'Programa de Incubação (Pre-Seed a Seed)', desc: 'Mentoria orientada para fundadores, acesso a espaços em Lisboa, investidores e 0% de equity.', href: '/programs/#incubation', cta: 'Ver Incubação' },
      scale: { title: 'Global ScalingUp (6 Meses · 4 Ecossistemas)', desc: 'Escale na Europa, MENA, EUA e Brasil numa coorte desenhada para startups em fase de crescimento.', href: '/programs/#scaling-up', cta: 'Ver Global ScalingUp' },
      sector: { title: 'Programas Temáticos & Pilotos (Carbon 0 · FoodTech)', desc: 'Co-crie pilotos reais com Turismo de Portugal, Delta, Jerónimo Martins, Brisa, AstraZeneca e CML.', href: '/programs/#thematic', cta: 'Ver Programas Setoriais' },
      relocate: { title: 'Soft Landing & Guia Porquê Lisboa', desc: 'Imersão de 3 dias sobre vistos, fiscalidade, fundos europeus, contratação e apresentações 1:1.', href: '/why-lisbon/', cta: 'Explorar Soft Landing' },
      hub: { title: 'Hubs de Inovação Especializados (6 Comunidades)', desc: 'Adira ao AIhub, Greenhub, Healthhub, Engineers Hub, Gaminghub ou Beato Innovation District.', href: '/hubs/', cta: 'Comparar 6 Hubs' }
    }
  };

  const pathChips = document.querySelectorAll('[data-path-stage]');
  const pathOut = document.getElementById('path-recommendation');
  const renderPath = () => {
    if (!pathOut) return;
    const p = paths[lang][activeStage];
    pathOut.innerHTML = `
      <div>
        <p class="path-rec__eyebrow">${i18n[lang].rec_label}</p>
        <h3 class="path-rec__title">${p.title}</h3>
        <p class="path-rec__desc">${p.desc}</p>
      </div>
      <a class="btn btn--primary" href="${p.href}">${p.cta}</a>
    `;
  };

  pathChips.forEach((chip) => {
    chip.addEventListener('click', () => {
      pathChips.forEach((c) => c.setAttribute('aria-pressed', 'false'));
      chip.setAttribute('aria-pressed', 'true');
      activeStage = chip.getAttribute('data-path-stage');
      renderPath();
    });
  });

  // 4. Startups Directory live search & sector filter
  const searchInput = document.getElementById('startup-search');
  const sectorSelect = document.getElementById('startup-sector');
  const startupCards = document.querySelectorAll('[data-startup-card]');
  const startupCount = document.getElementById('startup-count');
  const filterStartups = () => {
    if (!startupCards.length) return;
    const q = (searchInput?.value || '').trim().toLowerCase();
    const sec = (sectorSelect?.value || 'all').toLowerCase();
    let visible = 0;
    startupCards.forEach((card) => {
      const hay = (card.getAttribute('data-search') || '').toLowerCase();
      const csec = (card.getAttribute('data-sector') || '').toLowerCase();
      const show = (!q || hay.includes(q)) && (sec === 'all' || csec.includes(sec));
      card.hidden = !show;
      if (show) visible++;
    });
    if (startupCount) {
      startupCount.textContent = i18n[lang].showing_tpl.replace('{v}', visible).replace('{t}', startupCards.length);
    }
  };
  searchInput?.addEventListener('input', filterStartups);
  sectorSelect?.addEventListener('change', filterStartups);

  const applyLang = (l, persist = false) => {
    lang = l;
    document.documentElement.lang = l;
    if (persist) safeSet('ufl_lang', l);
    if (langBtn) {
      langBtn.textContent = l === 'en' ? 'PT' : 'EN';
      langBtn.setAttribute('aria-pressed', String(l === 'pt'));
      langBtn.setAttribute('aria-label', l === 'en' ? 'Mudar idioma para Português' : 'Switch language to English');
    }
    const dict = i18n[l];
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const k = el.getAttribute('data-i18n');
      if (dict[k]) el.textContent = dict[k];
    });
    const heroH1 = document.querySelector('.hero h1');
    if (heroH1) heroH1.setAttribute('aria-label', dict.hero_h1_aria);
    renderPath();
    filterStartups();
  };
  applyLang(lang, false);
  langBtn?.addEventListener('click', () => applyLang(lang === 'en' ? 'pt' : 'en', true));

  // 5. Audit Findings Table filter on /audit/
  const auditBtns = document.querySelectorAll('[data-audit-filter]');
  const auditRows = document.querySelectorAll('[data-finding-pillar]');
  auditBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      auditBtns.forEach((b) => b.setAttribute('aria-pressed', 'false'));
      btn.setAttribute('aria-pressed', 'true');
      const f = btn.getAttribute('data-audit-filter');
      auditRows.forEach((row) => {
        row.hidden = !(f === 'all' || row.getAttribute('data-finding-pillar') === f || row.getAttribute('data-finding-sev') === f);
      });
    });
  });
})();
