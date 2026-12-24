/* =========================================================
   КУРСОР — общая логика: каталог, подписка, демо-оплата, кабинет
   ========================================================= */
(function () {
  'use strict';

  const DATA = window.KURSOR_DATA || { courses: [], subscription: {}, totalPrice: 3940, totalLessons: 90 };
  const COURSES = DATA.courses || [];
  const DEMO = DATA.demoCourse || null;
  const ALL_COURSES = DEMO ? [DEMO, ...COURSES] : COURSES;
  const COURSE_MAP = {};
  ALL_COURSES.forEach((c) => { COURSE_MAP[c.slug] = c; });
  const SUB = DATA.subscription || { monthly: 799, annual: 5990, annual_per_month: 499, annual_save: 3598, annual_save_percent: 38 };
  const TOTAL_PRICES = DATA.totalPrice || 3940;
  const TOTAL_LESSONS = DATA.totalLessons || 90;
  const STORAGE_KEY = 'kursor_state_v1';
  const BASE = document.querySelector('meta[name="kursor-base"]')?.getAttribute('content') || '';
  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Утилиты ---------- */
  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const esc = (value) => String(value == null ? '' : value)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  const nbspPrice = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  const plural = (n, one, few, many) => {
    const a = Math.abs(n) % 100; const b = a % 10;
    if (a > 10 && a < 20) return many;
    if (b > 1 && b < 5) return few;
    if (b === 1) return one;
    return many;
  };
  const courseWords = (n) => `${n} ${plural(n, 'курс', 'курса', 'курсов')}`;
  const flattenCourses = (courses) => {
    const flat = [];
    courses.forEach((c) => { c.lesson_list.forEach((l) => flat.push(l)); });
    return flat;
  };
  const parsePlanPrice = (plan) => (plan === 'annual' ? SUB.annual : SUB.monthly);
  const planTitle = (plan) => (plan === 'annual' ? 'Годовая подписка' : 'Месячная подписка');
  const planShort = (plan) => (plan === 'annual' ? 'Годовая' : 'Месячная');
  const planSuffix = (plan) => (plan === 'annual' ? '/ год' : '/ мес');

  /* ---------- Ссылки ---------- */
  const courseUrl = (slug) => BASE + 'courses/' + slug + '.html';
  const learnUrl = (slug, lesson) => BASE + 'learn.html?course=' + encodeURIComponent(slug) + (lesson != null ? '&lesson=' + lesson : '');
  const accountUrl = () => BASE + 'account.html';
  const isHome = () => document.body.classList.contains('page-home');
  const coursesHashHref = () => (isHome() ? '#courses' : BASE + 'index.html#courses');

  /* ---------- Состояние ---------- */
  function defaultState() {
    return { user: null, subscription: null, purchases: [], progress: {} };
  }
  function normalizeState(raw) {
    const s = raw && typeof raw === 'object' ? raw : {};
    return {
      user: s.user && typeof s.user === 'object' && s.user.name ? { name: String(s.user.name), email: String(s.user.email || ''), createdAt: s.user.createdAt || null } : null,
      subscription: s.subscription && typeof s.subscription === 'object' ? s.subscription : null,
      purchases: Array.isArray(s.purchases) ? s.purchases.filter((p) => p && p.slug) : [],
      progress: s.progress && typeof s.progress === 'object' ? s.progress : {},
    };
  }
  function loadState() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      return raw ? normalizeState(JSON.parse(raw)) : defaultState();
    } catch (err) {
      return defaultState();
    }
  }
  let state = loadState();
  function saveState(next) {
    state = normalizeState(next);
    try { window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (err) { /* приватный режим */ }
    document.dispatchEvent(new CustomEvent('kursor:statechange', { detail: state }));
    syncChrome();
    syncCoursePage();
    renderAccount();
  }
  function hasActiveSub() {
    const s = state.subscription;
    if (!s || !s.active || !s.renewsAt) return false;
    return new Date(s.renewsAt).getTime() > Date.now();
  }
  function ownsCourse(slug) {
    return state.purchases.some((p) => p.slug === slug);
  }
  function hasAccess(slug) {
    return Boolean(DEMO && slug === DEMO.slug) || ownsCourse(slug) || hasActiveSub();
  }
  function getProgress(slug, course) {
    const p = state.progress[slug] || {};
    const completed = Array.isArray(p.completed) ? p.completed.filter((n) => Number.isInteger(n) && n >= 0) : [];
    const total = course ? course.lessons_count : 0;
    const clean = total ? Array.from(new Set(completed.filter((n) => n < total))).sort((a, b) => a - b) : Array.from(new Set(completed)).sort((a, b) => a - b);
    const last = Number.isInteger(p.last) ? p.last : 0;
    return { completed: clean, last, updatedAt: p.updatedAt || null };
  }
  function formatDate(iso) {
    try {
      return new Date(iso).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' });
    } catch (err) { return ''; }
  }
  function addDays(date, days) {
    const d = new Date(date.getTime());
    d.setDate(d.getDate() + days);
    return d;
  }
  function firstName(name) {
    return String(name || '').trim().split(/\s+/)[0] || 'друг';
  }

  /* ---------- Тосты ---------- */
  let toastStack = null;
  function toast(message, duration) {
    if (!toastStack) {
      toastStack = document.createElement('div');
      toastStack.className = 'toast-stack';
      toastStack.setAttribute('role', 'status');
      toastStack.setAttribute('aria-live', 'polite');
      document.body.appendChild(toastStack);
    }
    while (toastStack.children.length >= 2) toastStack.removeChild(toastStack.firstElementChild);
    const el = document.createElement('div');
    el.className = 'toast';
    el.textContent = message;
    toastStack.appendChild(el);
    const ms = duration || 3400;
    window.setTimeout(() => {
      el.classList.add('is-out');
      window.setTimeout(() => { if (el.parentNode) el.parentNode.removeChild(el); }, 320);
    }, ms);
  }

  /* ---------- Модальные окна ---------- */
  const activeModals = [];
  const modalTriggers = new WeakMap();
  let checkoutBusy = false;

  function injectModals() {
    if ($('#checkoutModal')) return;
    const html = `
    <div class="modal" id="checkoutModal" aria-hidden="true">
      <div class="modal-backdrop" data-close-modal></div>
      <div class="modal-dialog modal-dialog--checkout" id="checkoutDialog" role="dialog" aria-modal="true" aria-labelledby="checkoutTitle" tabindex="-1">
        <button class="modal-close" type="button" aria-label="Закрыть окно" data-close-modal>×</button>
        <div class="checkout-body" id="checkoutBody">
          <div class="checkout-summary">
            <span class="summary-kicker">Оформление заказа</span>
            <span class="summary-badge" id="checkoutBadge">Подписка КУРСОР</span>
            <h3 id="checkoutTitle">Все 10 курсов</h3>
            <p id="checkoutDesc"></p>
            <div class="summary-switch" id="checkoutPlanSwitch" role="group" aria-label="Период подписки">
              <button type="button" data-checkout-plan="monthly">Месяц · ${SUB.monthly} ₽</button>
              <button type="button" data-checkout-plan="annual">Год · ${nbspPrice(SUB.annual)} ₽ <em>−${SUB.annual_save_percent}%</em></button>
            </div>
            <ul class="summary-list" id="checkoutPerks"></ul>
            <div class="summary-total">
              <div>
                <span>Итого сегодня</span>
                <span class="summary-old" id="checkoutOld" hidden></span>
              </div>
              <b id="checkoutTotal">${SUB.monthly} ₽</b>
            </div>
            <div class="summary-demo">Демо-режим · платёж не проводится, деньги не списываются</div>
          </div>
          <div class="checkout-form-wrap">
            <h4 id="checkoutFormHeading">Куда отправить доступ?</h4>
            <p class="form-hint" id="checkoutFormHint">Аккаунт создастся автоматически в этом браузере.</p>
            <form class="checkout-form" id="checkoutForm" novalidate>
              <label class="field" data-field="name">
                <span>Имя <em>как к тебе обращаться</em></span>
                <input id="checkoutName" name="name" type="text" autocomplete="name" placeholder="Например, Аня" maxlength="40" required>
                <small class="field-err" hidden></small>
              </label>
              <label class="field" data-field="email">
                <span>Email <em>для чека и доступа</em></span>
                <input id="checkoutEmail" name="email" type="email" autocomplete="email" placeholder="you@example.com" maxlength="80" required>
                <small class="field-err" hidden></small>
              </label>
              <fieldset class="pay-methods">
                <legend>Способ оплаты</legend>
                <div class="pay-opts">
                  <label class="pay-option"><input type="radio" name="checkoutPay" value="card" checked><span class="pay-card"><b>Карта</b><small>Visa · Mir · Mastercard</small></span></label>
                  <label class="pay-option"><input type="radio" name="checkoutPay" value="sbp"><span class="pay-card"><b>СБП</b><small>по QR-коду</small></span></label>
                </div>
              </fieldset>
              <div class="form-error" id="checkoutError" role="alert" hidden></div>
              <button class="btn btn-ink btn-lg btn-block" type="submit" id="checkoutSubmit"><span id="checkoutSubmitLabel">Активировать подписку</span> <span class="arr" aria-hidden="true">→</span></button>
              <p class="form-legal">Нажимая кнопку, ты подтверждаешь, что это демо-режим: платёж не проводится, деньги не списываются.</p>
            </form>
          </div>
        </div>
        <div class="checkout-success" id="checkoutSuccess" hidden>
          <div class="success-mark" aria-hidden="true"><svg viewBox="0 0 34 34" fill="none"><path d="M7 17.5 14 24.5 27.5 9.5" stroke="#0b0c0e" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
          <h3 id="successTitle" tabindex="-1">Подписка активна!</h3>
          <p id="successText"></p>
          <div class="success-order" id="successOrder"></div>
          <div class="success-actions" id="successActions"></div>
          <p class="success-demo">Демо-режим: доступ сохранён только в этом браузере. Деньги не списывались.</p>
        </div>
      </div>
    </div>

    <div class="modal" id="authModal" aria-hidden="true">
      <div class="modal-backdrop" data-close-modal></div>
      <div class="modal-dialog modal-dialog--sm modal-dialog--dark" role="dialog" aria-modal="true" aria-labelledby="authTitle" tabindex="-1">
        <button class="modal-close" type="button" aria-label="Закрыть окно" data-close-modal>×</button>
        <div class="simple-modal">
          <div class="modal-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="8" r="4" stroke="currentColor" stroke-width="2"/><path d="M4.5 20c.8-3.6 3.6-5.5 7.5-5.5s6.7 1.9 7.5 5.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></div>
          <h3 id="authTitle">Вход в КУРСОР</h3>
          <p>В демо-режиме всё просто: укажи имя и email — аккаунт сохранится в этом браузере, без пароля и подтверждений.</p>
          <form id="authForm" novalidate>
            <label class="field" data-field="name">
              <span>Имя</span>
              <input id="authName" name="name" type="text" autocomplete="name" placeholder="Как тебя зовут?" maxlength="40" required>
              <small class="field-err" hidden></small>
            </label>
            <label class="field" data-field="email">
              <span>Email</span>
              <input id="authEmail" name="email" type="email" autocomplete="email" placeholder="you@example.com" maxlength="80" required>
              <small class="field-err" hidden></small>
            </label>
            <div class="form-error" id="authError" role="alert" hidden></div>
            <button class="btn btn-lime btn-lg btn-block" type="submit">Войти в аккаунт <span class="arr" aria-hidden="true">→</span></button>
          </form>
          <p class="demo-note" style="margin-top:14px">Демо-режим: данные не отправляются на сервер</p>
        </div>
      </div>
    </div>

    <div class="modal" id="confirmModal" aria-hidden="true">
      <div class="modal-backdrop" data-close-modal></div>
      <div class="modal-dialog modal-dialog--sm" role="dialog" aria-modal="true" aria-labelledby="confirmTitle" tabindex="-1">
        <button class="modal-close" type="button" aria-label="Закрыть окно" data-close-modal>×</button>
        <div class="simple-modal">
          <div class="modal-icon" id="confirmIcon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><path d="M12 3.5 21 19H3L12 3.5Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M12 9.5v4.5M12 16.8v.2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></div>
          <h3 id="confirmTitle">Подтвердить действие?</h3>
          <p id="confirmText"></p>
          <div class="simple-modal-actions">
            <button class="btn btn-ink" type="button" id="confirmOk">Подтвердить</button>
            <button class="btn btn-outline" type="button" id="confirmCancel">Отмена</button>
          </div>
        </div>
      </div>
    </div>`;
    const holder = document.createElement('div');
    holder.innerHTML = html;
    while (holder.firstElementChild) document.body.appendChild(holder.firstElementChild);
  }

  function focusableIn(root) {
    return $$('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])', root)
      .filter((el) => el.offsetParent !== null && !el.hidden && el.getAttribute('aria-hidden') !== 'true');
  }

  function openModal(modal, trigger) {
    if (!modal) return;
    injectModals();
    if (trigger) modalTriggers.set(modal, trigger);
    if (!activeModals.includes(modal)) activeModals.push(modal);
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.classList.add('modal-open');
    window.requestAnimationFrame(() => {
      const dialog = $('.modal-dialog', modal);
      if (!dialog) return;
      const auto = $('[data-autofocus]', dialog);
      if (auto) { auto.focus({ preventScroll: true }); return; }
      const focusables = focusableIn(dialog);
      if (focusables.length) focusables[0].focus({ preventScroll: true });
      else dialog.focus({ preventScroll: true });
    });
  }

  function closeModal(modal) {
    if (!modal) return;
    if (modal.id === 'checkoutModal' && checkoutBusy) return;
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
    const idx = activeModals.indexOf(modal);
    if (idx !== -1) activeModals.splice(idx, 1);
    if (!activeModals.length) document.body.classList.remove('modal-open');
    const trigger = modalTriggers.get(modal);
    if (trigger && document.contains(trigger) && typeof trigger.focus === 'function') {
      window.setTimeout(() => { try { trigger.focus({ preventScroll: true }); } catch (err) { /* noop */ } }, 30);
    }
  }

  function closeTopModal() {
    if (!activeModals.length) return;
    closeModal(activeModals[activeModals.length - 1]);
  }

  /* ---------- Валидация ---------- */
  const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  function setFieldError(field, message) {
    if (!field) return;
    field.classList.toggle('has-error', Boolean(message));
    const input = $('input', field);
    if (input) input.setAttribute('aria-invalid', message ? 'true' : 'false');
    const err = $('.field-err', field);
    if (err) { err.textContent = message || ''; err.hidden = !message; }
  }

  function validateFields(fields) {
    let firstInvalid = null;
    fields.forEach(({ input, message }) => {
      const field = input.closest('.field');
      if (message) {
        setFieldError(field, message);
        if (!firstInvalid) firstInvalid = input;
      } else {
        setFieldError(field, '');
      }
    });
    if (firstInvalid) firstInvalid.focus();
    return !firstInvalid;
  }

  /* ---------- Checkout ---------- */
  let checkoutCtx = null;
  let billing = 'monthly';

  function checkoutButtonBusy(busy) {
    checkoutBusy = busy;
    const btn = $('#checkoutSubmit');
    if (!btn) return;
    btn.disabled = busy;
    btn.classList.toggle('is-loading', busy);
    if (busy) {
      const label = $('#checkoutSubmitLabel');
      if (label) label.innerHTML = '<span class="spinner" aria-hidden="true"></span> Обрабатываем…';
    } else {
      renderCheckoutSummary();
    }
  }

  function renderCheckoutSummary() {
    if (!checkoutCtx) return;
    const isSub = checkoutCtx.type === 'subscription';
    const c = isSub ? null : COURSE_MAP[checkoutCtx.slug];
    if (!isSub && !c) return;
    const dialog = $('#checkoutDialog');
    const summary = $('.checkout-summary');
    const plan = checkoutCtx.plan;

    if (dialog) dialog.style.setProperty('--accent', isSub ? 'var(--lime)' : c.accent);
    if (summary) summary.style.setProperty('--accent', isSub ? 'var(--lime)' : c.accent);

    $('#checkoutBadge').textContent = isSub ? 'Подписка КУРСОР' : `Курс ${c.num} · ${c.category}`;
    $('#checkoutTitle').textContent = isSub ? 'Все 10 курсов' : c.title;

    const planSwitch = $('#checkoutPlanSwitch');
    planSwitch.hidden = !isSub;
    if (isSub) {
      $$('[data-checkout-plan]', planSwitch).forEach((btn) => {
        const active = btn.getAttribute('data-checkout-plan') === plan;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
    }

    let desc = '';
    let perks = [];
    let total = 0;
    let oldLine = '';
    let formHint = 'Аккаунт создастся автоматически в этом браузере.';
    let submitLabel = '';

    if (isSub) {
      const annual = plan === 'annual';
      total = parsePlanPrice(plan);
      desc = annual
        ? `Доступ ко всем 10 курсам на 365 дней. Это ${SUB.annual_per_month} ₽ в месяц — выгода ${SUB.annual_save_percent}% по сравнению с помесячной оплатой.`
        : 'Доступ ко всем 10 курсам на 30 дней. Все уроки, практики и проекты — без доплат за отдельные курсы.';
      perks = annual
        ? ['Все 10 курсов — 0 ₽ доплат', `${SUB.annual_per_month} ₽ в месяц · экономия ${nbspPrice(SUB.annual_save)} ₽ в год`, '90 уроков и 10 проектов', 'Отмена в любой момент']
        : ['Все 10 курсов — 0 ₽ доплат', '90 уроков и 10 проектов', 'Новые курсы внутри подписки', 'Отмена в любой момент'];
      oldLine = `вместо ${nbspPrice(TOTAL_PRICES)} ₽ по отдельности`;
      formHint = 'Аккаунт создастся автоматически в этом браузере. После оплаты откроются все 10 курсов.';
      submitLabel = annual ? `Активировать подписку за ${nbspPrice(SUB.annual)} ₽` : `Активировать подписку за ${SUB.monthly} ₽`;
    } else {
      total = c.price;
      desc = `Доступ к курсу навсегда: ${c.lessons_count} уроков, практики и финальный проект «${c.project.title}».`;
      perks = [`${c.lessons_count} уроков и практик`, 'Финальный проект в портфолио', 'Доступ навсегда', 'Прогресс в личном кабинете'];
      formHint = 'Аккаунт создастся автоматически. Курс откроется сразу после демо-оплаты.';
      submitLabel = `Купить курс за ${nbspPrice(c.price)} ₽`;
    }

    $('#checkoutDesc').textContent = desc;
    $('#checkoutPerks').innerHTML = perks.map((p) => `<li>${esc(p)}</li>`).join('');
    $('#checkoutTotal').textContent = `${nbspPrice(total)} ₽`;
    const oldEl = $('#checkoutOld');
    oldEl.hidden = !oldLine;
    oldEl.innerHTML = oldLine ? `вместо <s>${nbspPrice(TOTAL_PRICES)} ₽</s> по отдельности` : '';
    $('#checkoutFormHint').textContent = formHint;
    const label = $('#checkoutSubmitLabel');
    if (label) label.textContent = submitLabel;
  }

  function resetCheckoutForm() {
    const form = $('#checkoutForm');
    if (!form) return;
    form.reset();
    const payCard = $('input[name="checkoutPay"][value="card"]', form);
    if (payCard) payCard.checked = true;
    $$('.field', form).forEach((f) => setFieldError(f, ''));
    const err = $('#checkoutError');
    err.hidden = true; err.textContent = '';
    $('#checkoutName').value = state.user ? state.user.name : '';
    $('#checkoutEmail').value = state.user ? state.user.email : '';
    $('#checkoutBody').hidden = false;
    $('#checkoutSuccess').hidden = true;
    checkoutButtonBusy(false);
  }

  function openCheckout(options) {
    injectModals();
    let ctx = Object.assign({}, options);
    if (ctx.type === 'course') {
      const c = COURSE_MAP[ctx.slug];
      if (!c) return;
      if (ownsCourse(ctx.slug)) { toast('Этот курс уже куплен навсегда — он открыт в кабинете'); return; }
      ctx.plan = null;
      ctx.sourceSlug = ctx.sourceSlug || ctx.slug;
    } else {
      ctx.type = 'subscription';
      if (hasActiveSub()) { toast('Подписка уже активна — все 10 курсов открыты'); return; }
      ctx.plan = ctx.plan === 'annual' ? 'annual' : 'monthly';
    }
    checkoutCtx = ctx;
    resetCheckoutForm();
    renderCheckoutSummary();
    const modal = $('#checkoutModal');
    openModal(modal, ctx.trigger || null);
    window.requestAnimationFrame(() => {
      const nameInput = $('#checkoutName');
      const emailInput = $('#checkoutEmail');
      if (!nameInput.value) nameInput.focus({ preventScroll: true });
      else if (!emailInput.value) emailInput.focus({ preventScroll: true });
    });
  }

  function completeCheckout() {
    if (!checkoutCtx) return;
    const ctx = checkoutCtx;
    const form = $('#checkoutForm');
    const name = $('#checkoutName').value.trim().replace(/\s+/g, ' ');
    const email = $('#checkoutEmail').value.trim().toLowerCase();
    const now = new Date();
    const next = JSON.parse(JSON.stringify(state));
    next.user = { name, email, createdAt: (state.user && state.user.createdAt) || now.toISOString() };

    let successTitle = '';
    let successText = '';
    let successOrder = '';
    let actions = [];

    if (ctx.type === 'subscription') {
      const annual = ctx.plan === 'annual';
      const days = annual ? 365 : 30;
      const price = parsePlanPrice(ctx.plan);
      next.subscription = {
        plan: ctx.plan, price, active: true,
        startedAt: now.toISOString(),
        renewsAt: addDays(now, days).toISOString(),
        cancelledAt: null,
      };
      successTitle = 'Подписка активна!';
      successText = `Все 10 курсов открыты. Приятной учёбы, ${firstName(name)}! Начать можно с любого курса — прогресс и доступы уже в личном кабинете.`;
      successOrder = `<span>${esc(planTitle(ctx.plan))}</span><b>${nbspPrice(price)} ₽</b>`;
      if (ctx.sourceSlug && COURSE_MAP[ctx.sourceSlug]) {
        actions.push({ label: 'Начать учиться', href: learnUrl(ctx.sourceSlug), kind: 'primary' });
      } else {
        actions.push({ label: 'Выбрать курс', href: coursesHashHref(), kind: 'primary' });
      }
      actions.push({ label: 'В личный кабинет', href: accountUrl(), kind: 'secondary' });
    } else {
      const c = COURSE_MAP[ctx.slug];
      next.purchases.push({ slug: c.slug, price: c.price, boughtAt: now.toISOString() });
      successTitle = 'Курс открыт!';
      successText = `«${c.title}» теперь твой навсегда. Начни с первого урока — или сначала загляни в программу и финальный проект.`;
      successOrder = `<span>${esc(c.num)} · ${esc(c.title)}</span><b>${nbspPrice(c.price)} ₽</b>`;
      actions.push({ label: 'Начать учиться', href: learnUrl(c.slug), kind: 'primary' });
      actions.push({ label: 'В личный кабинет', href: accountUrl(), kind: 'secondary' });
    }

    checkoutButtonBusy(false);
    saveState(next);

    $('#checkoutBody').hidden = true;
    const success = $('#checkoutSuccess');
    success.hidden = false;
    $('#successTitle').textContent = successTitle;
    $('#successText').textContent = successText;
    $('#successOrder').innerHTML = successOrder;
    $('#successActions').innerHTML = actions.map((a, i) => a.kind === 'primary'
      ? `<a class="btn btn-lime btn-lg" href="${esc(a.href)}" data-success-close${i === 0 ? ' data-autofocus' : ''}>${esc(a.label)} <span class="arr" aria-hidden="true">→</span></a>`
      : `<a class="btn btn-outline btn-lg" href="${esc(a.href)}" data-success-close>${esc(a.label)}</a>`
    ).join('');
    const dialog = $('#checkoutDialog');
    if (dialog) dialog.scrollTop = 0;
    const title = $('#successTitle');
    window.setTimeout(() => { try { title.focus({ preventScroll: true }); } catch (err) { /* noop */ } }, 60);
    document.dispatchEvent(new CustomEvent('kursor:checkout-complete', { detail: { type: ctx.type, slug: ctx.slug || null, sourceSlug: ctx.sourceSlug || null } }));
    checkoutCtx = ctx; // сохраняем для закрытия/фокуса
  }

  function initCheckoutForm() {
    const form = $('#checkoutForm');
    if (!form) return;
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      if (checkoutBusy || !checkoutCtx) return;
      const nameInput = $('#checkoutName');
      const emailInput = $('#checkoutEmail');
      const name = nameInput.value.trim();
      const email = emailInput.value.trim();
      const ok = validateFields([
        { input: nameInput, message: name.length < 2 ? 'Напиши имя — хотя бы 2 символа' : '' },
        { input: emailInput, message: !email ? 'Укажи email' : (!EMAIL_RE.test(email) ? 'Проверь email: нужен формат name@mail.ru' : '') },
      ]);
      if (!ok) return;
      const err = $('#checkoutError');
      err.hidden = true;
      checkoutButtonBusy(true);
      window.setTimeout(() => { completeCheckout(); }, 760);
    });
    $$('#checkoutForm input').forEach((input) => {
      input.addEventListener('input', () => {
        const field = input.closest('.field');
        if (field && field.classList.contains('has-error')) setFieldError(field, '');
      });
    });
    document.addEventListener('click', (e) => {
      const planBtn = e.target.closest('[data-checkout-plan]');
      if (!planBtn || !checkoutCtx || checkoutCtx.type !== 'subscription') return;
      const plan = planBtn.getAttribute('data-checkout-plan');
      if (plan !== checkoutCtx.plan) {
        checkoutCtx.plan = plan;
        renderCheckoutSummary();
      }
    });
  }

  /* ---------- Вход ---------- */
  function openAuthModal(trigger) {
    injectModals();
    const modal = $('#authModal');
    const form = $('#authForm');
    form.reset();
    $$('.field', form).forEach((f) => setFieldError(f, ''));
    const err = $('#authError'); err.hidden = true; err.textContent = '';
    if (state.user) { $('#authName').value = state.user.name; $('#authEmail').value = state.user.email; }
    openModal(modal, trigger || null);
    window.requestAnimationFrame(() => {
      const target = state.user ? $('#authEmail') : $('#authName');
      if (target) target.focus({ preventScroll: true });
    });
  }

  function initAuthForm() {
    const form = $('#authForm');
    if (!form) return;
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const nameInput = $('#authName');
      const emailInput = $('#authEmail');
      const name = nameInput.value.trim().replace(/\s+/g, ' ');
      const email = emailInput.value.trim().toLowerCase();
      const ok = validateFields([
        { input: nameInput, message: name.length < 2 ? 'Напиши имя — хотя бы 2 символа' : '' },
        { input: emailInput, message: !email ? 'Укажи email' : (!EMAIL_RE.test(email) ? 'Проверь email: нужен формат name@mail.ru' : '') },
      ]);
      if (!ok) return;
      const next = JSON.parse(JSON.stringify(state));
      next.user = { name, email, createdAt: (state.user && state.user.createdAt) || new Date().toISOString() };
      const wasOnAccount = Boolean($('#accountApp'));
      saveState(next);
      closeModal($('#authModal'));
      toast(`Привет, ${firstName(name)}! Аккаунт сохранён в этом браузере`);
      if (!wasOnAccount) {
        window.setTimeout(() => { window.location.href = accountUrl(); }, 350);
      }
    });
    $$('#authForm input').forEach((input) => {
      input.addEventListener('input', () => {
        const field = input.closest('.field');
        if (field && field.classList.contains('has-error')) setFieldError(field, '');
      });
    });
  }

  /* ---------- Подтверждение ---------- */
  let confirmAction = null;
  function openConfirm(opts) {
    injectModals();
    const modal = $('#confirmModal');
    $('#confirmTitle').textContent = opts.title || 'Подтвердить действие?';
    $('#confirmText').textContent = opts.text || '';
    const okBtn = $('#confirmOk');
    const cancelBtn = $('#confirmCancel');
    okBtn.textContent = opts.confirmLabel || 'Подтвердить';
    cancelBtn.textContent = opts.cancelLabel || 'Отмена';
    okBtn.className = 'btn ' + (opts.danger ? 'btn-ink' : 'btn-lime');
    confirmAction = typeof opts.onConfirm === 'function' ? opts.onConfirm : null;
    openModal(modal, opts.trigger || null);
    window.requestAnimationFrame(() => cancelBtn.focus({ preventScroll: true }));
  }
  function initConfirm() {
    const okBtn = $('#confirmOk');
    const cancelBtn = $('#confirmCancel');
    if (!okBtn) return;
    okBtn.addEventListener('click', () => {
      const fn = confirmAction; confirmAction = null;
      closeModal($('#confirmModal'));
      if (fn) fn();
    });
    cancelBtn.addEventListener('click', () => { confirmAction = null; closeModal($('#confirmModal')); });
  }

  /* ---------- Кабинет ---------- */
  function renderAccount() {
    const app = $('#accountApp');
    if (!app) return;
    const loading = $('#accountLoading');
    if (loading) loading.hidden = true;
    app.hidden = false;
    if (!state.user) {
      app.innerHTML = `
      <div class="account-empty">
        <div class="ae-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><path d="M12 2.8 14.9 9l6.7.8-5 4.5 1.4 6.6L12 17.6 6 20.9l1.4-6.6-5-4.5L9.1 9 12 2.8Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg></div>
        <h2>Аккаунт пока не создан</h2>
        <p>Оформи подписку или купи любой курс — аккаунт появится автоматически. А можно просто войти по имени и email, чтобы осмотреться.</p>
        <div class="ae-actions">
          <a class="btn btn-lime btn-lg" href="index.html#courses">Выбрать курс <span class="arr" aria-hidden="true">→</span></a>
          <button class="btn btn-outline btn-lg" type="button" data-account-login>Войти без покупки</button>
        </div>
        <div class="ae-perks"><span>Все 10 курсов по подписке</span><span>Курсы навсегда от ${DATA.minPrice || 149} ₽</span><span>Прогресс сохраняется</span></div>
      </div>`;
      return;
    }

    const user = state.user;
    const sub = state.subscription;
    const subOn = hasActiveSub();
    const dashSub = $('.dash-sub');
    void dashSub;

    let subHtml = '';
    if (subOn) {
      subHtml = `
        <div class="dash-sub">
          <div class="dash-top"><span class="dash-label">Подписка КУРСОР</span><span class="status-pill on">Активна</span></div>
          <h3>Все 10 курсов открыты</h3>
          <p>Учись в своём темпе: доступ ко всем курсам, 90 урокам и проектам уже открыт. Подписка действует до ${esc(formatDate(sub.renewsAt))}.</p>
          <div class="dash-meta">
            <div><span>Тариф</span><b>${esc(planShort(sub.plan))} · ${esc(nbspPrice(sub.price))} ₽${sub.plan === 'annual' ? ' / год' : ' / мес'}</b></div>
            <div><span>Курсов открыто</span><b class="lime">10 из 10</b></div>
            <div><span>Доступ до</span><b>${esc(formatDate(sub.renewsAt))}</b></div>
          </div>
          <div class="dash-actions">
            <a class="btn btn-lime" href="index.html#courses">Выбрать курс <span class="arr" aria-hidden="true">→</span></a>
            <button class="btn btn-danger-ghost" type="button" data-account-cancel>Отменить подписку</button>
          </div>
        </div>`;
    } else {
      const had = Boolean(sub);
      subHtml = `
        <div class="dash-sub">
          <div class="dash-top"><span class="dash-label">Подписка КУРСОР</span><span class="status-pill off">${had ? 'Отменена' : 'Не активна'}</span></div>
          <h3>${had ? 'Подписка отменена' : 'Открой все 10 курсов'}</h3>
          <p>${had ? 'Доступ к курсам по подписке закрыт, но купленные навсегда курсы и прогресс остались. Подписку можно оформить заново в любой момент.' : `Одна подписка — весь каталог: ${SUB.monthly} ₽/мес или ${nbspPrice(SUB.annual)} ₽/год (${SUB.annual_per_month} ₽/мес). Или покупай курсы по отдельности от ${DATA.minPrice || 149} ₽. А общий демо-курс бесплатен всем.`}</p>
          <div class="dash-meta">
            <div><span>Курсов по подписке</span><b>10</b></div>
            <div><span>Цена подписки</span><b class="lime">от ${SUB.annual_per_month} ₽/мес</b></div>
            <div><span>Куплено навсегда</span><b>${state.purchases.length} ${plural(state.purchases.length, 'курс', 'курса', 'курсов')}</b></div>
          </div>
          <div class="dash-actions">
            <button class="btn btn-lime" type="button" data-account-upgrade>Оформить подписку <span class="arr" aria-hidden="true">→</span></button>
            <a class="btn btn-danger-ghost" href="index.html#courses">Купить курс отдельно</a>
          </div>
        </div>`;
    }

    const openCount = COURSES.filter((c) => hasAccess(c.slug)).length;
    let doneLessons = 0;
    COURSES.forEach((c) => { doneLessons += getProgress(c.slug, c).completed.length; });

    const cardsHtml = ALL_COURSES.map((c) => {
      const prog = getProgress(c.slug, c);
      const done = prog.completed.length;
      const pct = Math.round((done / c.lessons_count) * 100);
      const owned = ownsCourse(c.slug);
      const open = hasAccess(c.slug);
      const status = c.demo ? '<span class="my-access open">Бесплатно всем</span>' : (owned ? '<span class="my-access owned">Куплен навсегда</span>' : (open ? '<span class="my-access open">Доступен по подписке</span>' : '<span class="my-access closed">Закрыт</span>'));
      let nextLesson = prog.last;
      if (done < c.lessons_count) {
        const firstUndone = c.lesson_list.find((l) => !prog.completed.includes(l.index));
        nextLesson = firstUndone ? firstUndone.index : 0;
      }
      const foot = c.demo
        ? `<a class="my-link" href="${learnUrl(c.slug, nextLesson)}">${done > 0 ? 'Продолжить демо' : 'Пройти бесплатно'}</a><span class="my-price"><b>0 ₽</b> · без подписки</span>`
        : (open
          ? `<a class="my-link" href="${learnUrl(c.slug, nextLesson)}">${done > 0 ? 'Продолжить' : 'Начать учиться'}</a><span class="my-price">${done === c.lessons_count ? '<b>Курс пройден ✓</b>' : 'Доступ открыт'}</span>`
          : `<a class="my-link" href="${courseUrl(c.slug)}">Открыть курс</a><span class="my-price"><b>0 ₽</b> с подпиской · или ${c.price} ₽</span>`);
      return `
      <article class="my-course">
        <div class="my-cover">${c.cover_svg}<span class="my-cover-num">${esc(c.num)}</span></div>
        <div class="my-info">
          <div class="my-badges"><span class="my-cat">${esc(c.category)}</span>${status}</div>
          <h3>${esc(c.title)}</h3>
          <div class="my-progress" aria-label="Пройдено ${done} из ${c.lessons_count} уроков">
            <div class="my-bar"><i class="${done === c.lessons_count ? 'full' : ''}" style="width:${pct}%"></i></div>
            <span>${done} / ${c.lessons_count} уроков</span>
          </div>
          <div class="my-foot">${foot}</div>
        </div>
      </article>`;
    }).join('');

    app.innerHTML = `
      <div class="account-head">
        <div>
          <span class="kicker">Твой прогресс</span>
          <h2>Привет, ${esc(firstName(user.name))}!</h2>
          <p>${esc(user.email)} · аккаунт хранится в этом браузере</p>
        </div>
        <button class="link-danger" type="button" data-account-reset>Сбросить демо-данные</button>
      </div>
      <div class="dash-grid">
        ${subHtml}
        <div class="dash-stats">
          <div class="stat-card"><span class="sc-label">Курсов доступно</span><span class="sc-value">${openCount}<small> / ${COURSES.length}</small></span></div>
          <div class="stat-card"><span class="sc-label">Уроков пройдено</span><span class="sc-value">${doneLessons}<small> / ${TOTAL_LESSONS}</small></span></div>
          <div class="stat-card"><span class="sc-label">Куплено навсегда</span><span class="sc-value">${state.purchases.length}<small> ${plural(state.purchases.length, 'курс', 'курса', 'курсов')}</small></span></div>
        </div>
      </div>
      <div class="my-head">
        <div>
          <span class="kicker">${subOn ? 'Подписка открыла всё' : 'Твоя библиотека'}</span>
          <h2>Мои курсы</h2>
        </div>
        <p>${subOn ? 'Все 10 курсов доступны по подписке. Выбирай любой и продолжай с того места, где остановился.' : 'Купленные курсы и курсы по подписке отмечены значком доступа. Остальные можно открыть в один клик.'}</p>
      </div>
      <div class="my-grid">${cardsHtml}</div>
      <p class="account-demo-note">Демо-режим: аккаунт, подписка, покупки и прогресс уроков хранятся только в этом браузере и не синхронизируются между устройствами. Реальные платежи не подключены.</p>`;
  }

  function cancelSubscription() {
    if (!state.subscription) return;
    const next = JSON.parse(JSON.stringify(state));
    next.subscription.active = false;
    next.subscription.cancelledAt = new Date().toISOString();
    saveState(next);
    toast('Подписка отменена. Купленные навсегда курсы и прогресс остались');
  }

  function resetAccount() {
    state = defaultState();
    try { window.localStorage.removeItem(STORAGE_KEY); } catch (err) { /* noop */ }
    document.dispatchEvent(new CustomEvent('kursor:statechange', { detail: state }));
    syncChrome();
    syncCoursePage();
    renderAccount();
    toast('Демо-данные очищены');
  }

  /* ---------- Синхронизация шапки и страницы курса ---------- */
  function syncChrome() {
    const logged = Boolean(state.user);
    $$('[data-account-link]').forEach((el) => {
      el.hidden = !logged;
      if (logged) {
        const initial = Array.from(String(state.user.name).trim())[0] || 'Я';
        $$('[data-user-initial]', el).forEach((n) => { n.textContent = initial.toUpperCase(); });
        $$('[data-user-name]', el).forEach((n) => { n.textContent = firstName(state.user.name); });
        el.setAttribute('aria-label', 'Личный кабинет — ' + state.user.name);
      }
    });
    $$('[data-open-auth]').forEach((btn) => { btn.hidden = logged; });
  }

  function syncCoursePage() {
    const primaryBtns = $$('[data-course-primary]');
    if (!primaryBtns.length) return;
    primaryBtns.forEach((btn) => {
      const slug = btn.getAttribute('data-slug');
      const c = COURSE_MAP[slug];
      if (!c) return;
      if (c.demo) {
        const done = getProgress(slug, c).completed.length;
        btn.textContent = done > 0 ? 'Продолжить демо →' : 'Начать бесплатно →';
        btn.classList.remove('btn-has-access');
      } else if (hasAccess(slug)) {
        const done = getProgress(slug, c).completed.length;
        btn.textContent = done > 0 ? 'Продолжить обучение' : 'Начать учиться';
        btn.classList.add('btn-has-access');
      } else {
        btn.textContent = 'Учиться по подписке — 0 ₽';
        btn.classList.remove('btn-has-access');
      }
    });
    $$('[data-course-buy]').forEach((btn) => {
      const slug = btn.getAttribute('data-slug');
      const c = COURSE_MAP[slug];
      if (!c) return;
      if (ownsCourse(slug)) {
        btn.textContent = 'Куплено навсегда ✓';
        btn.disabled = true;
        btn.classList.add('is-owned');
      } else {
        btn.textContent = `Купить навсегда за ${nbspPrice(c.price)} ₽`;
        btn.disabled = false;
        btn.classList.remove('is-owned');
      }
    });
  }

  /* ---------- Каталог ---------- */
  function initCatalog() {
    const grid = $('#courseGrid');
    if (!grid) return;
    const allCards = $$('[data-course-card]', grid);
    const promo = $('[data-promo-tile]', grid);
    const chips = $$('[data-filter]');
    const search = $('#catalogSearch');
    const clearBtn = $('#searchClear');
    const sortSelect = $('#catalogSort');
    const countEl = $('#catalogCount');
    const resetBtn = $('#resetFilters');
    const empty = $('#catalogEmpty');
    const emptyReset = $('#emptyReset');
    if (!allCards.length) return;

    const total = allCards.length;
    const view = { category: 'all', query: '', sort: 'price-asc' };
    const norm = (s) => String(s || '').toLowerCase().replace(/ё/g, 'е').replace(/\s+/g, ' ').trim();

    function apply() {
      const q = norm(view.query);
      let visible = 0;
      const matched = [];
      allCards.forEach((card) => {
        const catOk = view.category === 'all' || card.getAttribute('data-category') === view.category;
        const queryOk = !q || norm(card.getAttribute('data-search')).includes(q);
        const show = catOk && queryOk;
        card.hidden = !show;
        if (show) { visible += 1; matched.push(card); }
      });

      matched.sort((a, b) => {
        const pa = Number(a.getAttribute('data-price'));
        const pb = Number(b.getAttribute('data-price'));
        if (view.sort === 'price-desc') return pb - pa || pa - pb;
        if (view.sort === 'popular') {
          const popDiff = Number(b.getAttribute('data-popular')) - Number(a.getAttribute('data-popular'));
          return popDiff || pa - pb;
        }
        return pa - pb;
      });
      // Сначала все карточки (скрытые — тоже, чтобы не терять порядок), затем промо-плитка
      allCards.forEach((card) => grid.appendChild(card));
      matched.forEach((card) => grid.appendChild(card));
      if (promo) {
        grid.appendChild(promo);
        promo.hidden = !(view.category === 'all' && !q);
      }

      const filtering = view.category !== 'all' || Boolean(q);
      if (countEl) countEl.innerHTML = `Показано <b>${visible}</b> из ${total} ${plural(total, 'курса', 'курсов', 'курсов')}`.replace('10 курса', '10 курсов');
      if (resetBtn) resetBtn.hidden = !filtering;
      if (clearBtn) clearBtn.hidden = !search.value;
      if (empty) empty.hidden = visible !== 0;
      grid.hidden = visible === 0;
      chips.forEach((chip) => {
        const active = chip.getAttribute('data-filter') === view.category;
        chip.classList.toggle('is-active', active);
        chip.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      if (sortSelect) sortSelect.value = view.sort;
    }

    function resetAll() {
      view.category = 'all'; view.query = ''; view.sort = 'price-asc';
      if (search) search.value = '';
      apply();
    }

    chips.forEach((chip) => chip.addEventListener('click', () => {
      view.category = chip.getAttribute('data-filter') || 'all';
      apply();
    }));
    if (search) {
      search.addEventListener('input', () => { view.query = search.value; apply(); });
      search.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && search.value) { e.preventDefault(); search.value = ''; view.query = ''; apply(); }
      });
    }
    if (clearBtn) clearBtn.addEventListener('click', () => { search.value = ''; view.query = ''; apply(); search.focus(); });
    if (sortSelect) sortSelect.addEventListener('change', () => { view.sort = sortSelect.value; apply(); });
    if (resetBtn) resetBtn.addEventListener('click', resetAll);
    if (emptyReset) emptyReset.addEventListener('click', resetAll);
    apply();
  }

  /* ---------- Тарифный переключатель на главной ---------- */
  function initBilling() {
    const switchEl = $('.plan-switch');
    if (switchEl) {
      $$('[data-billing]', switchEl).forEach((btn) => {
        btn.addEventListener('click', () => {
          billing = btn.getAttribute('data-billing') === 'annual' ? 'annual' : 'monthly';
          syncBillingUI();
        });
      });
    }
    syncBillingUI();
  }
  function syncBillingUI() {
    $$('[data-billing]').forEach((btn) => {
      const active = btn.getAttribute('data-billing') === billing;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-selected', active ? 'true' : 'false');
    });
    const price = parsePlanPrice(billing);
    $$('[data-sub-price]').forEach((el) => { el.textContent = `${nbspPrice(price)} ₽`; });
    $$('[data-sub-suffix]').forEach((el) => { el.textContent = planSuffix(billing); });
    $$('[data-sub-note]').forEach((el) => {
      el.textContent = billing === 'annual'
        ? `${SUB.annual_per_month} ₽ в месяц · экономия ${nbspPrice(SUB.annual_save)} ₽ в год`
        : 'Оплата каждый месяц. Отмена в любой момент.';
    });
    $$('[data-sub-cta-price]').forEach((el) => { el.textContent = `${nbspPrice(price)} ₽`; });
  }

  /* ---------- FAQ и программа курса ---------- */
  function initFaq() {
    const items = $$('.faq-item');
    if (!items.length) return;
    items.forEach((item) => {
      const btn = $('.faq-q', item);
      if (!btn) return;
      btn.addEventListener('click', () => {
        const willOpen = !item.classList.contains('is-open');
        items.forEach((other) => {
          other.classList.remove('is-open');
          const b = $('.faq-q', other);
          if (b) b.setAttribute('aria-expanded', 'false');
        });
        if (willOpen) {
          item.classList.add('is-open');
          btn.setAttribute('aria-expanded', 'true');
        }
      });
    });
  }

  function initProgram() {
    const modules = $$('[data-module]');
    if (!modules.length) return;
    modules.forEach((mod) => {
      const btn = $('.program-toggle', mod);
      if (!btn) return;
      btn.addEventListener('click', () => {
        const willOpen = !mod.classList.contains('is-open');
        modules.forEach((other) => {
          other.classList.remove('is-open');
          const b = $('.program-toggle', other);
          if (b) b.setAttribute('aria-expanded', 'false');
        });
        if (willOpen) {
          mod.classList.add('is-open');
          btn.setAttribute('aria-expanded', 'true');
        }
      });
    });
  }

  /* ---------- Reveal + hero spotlight ---------- */
  function initReveal() {
    const els = $$('[data-reveal]');
    if (!els.length) return;
    if (!('IntersectionObserver' in window) || reduceMotion) {
      els.forEach((el) => el.classList.add('is-visible'));
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -36px 0px' });
    els.forEach((el) => io.observe(el));
  }

  function initHeroSpot() {
    const hero = $('.hero');
    const spot = $('#heroSpot');
    if (!hero || !spot || reduceMotion) return;
    if (window.matchMedia && !window.matchMedia('(pointer: fine)').matches) return;
    let raf = null;
    hero.addEventListener('pointermove', (e) => {
      if (raf) return;
      raf = window.requestAnimationFrame(() => {
        const rect = hero.getBoundingClientRect();
        spot.style.setProperty('--mx', ((e.clientX - rect.left) / rect.width) * 100 + '%');
        spot.style.setProperty('--my', ((e.clientY - rect.top) / rect.height) * 100 + '%');
        raf = null;
      });
    });
  }

  /* ---------- Меню и скролл шапки ---------- */
  function initHeader() {
    const header = $('#siteHeader');
    const burger = $('.burger');
    const menu = $('#mobileMenu');
    if (header) {
      const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 14);
      onScroll();
      window.addEventListener('scroll', onScroll, { passive: true });
    }
    if (burger && menu) {
      const setOpen = (open) => {
        burger.setAttribute('aria-expanded', open ? 'true' : 'false');
        burger.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
        menu.hidden = !open;
      };
      burger.addEventListener('click', () => setOpen(menu.hidden));
      menu.addEventListener('click', (e) => { if (e.target.closest('a, button')) setOpen(false); });
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !menu.hidden) { setOpen(false); burger.focus(); } });
      document.addEventListener('click', (e) => {
        if (menu.hidden) return;
        if (e.target.closest('#mobileMenu') || e.target.closest('.burger')) return;
        setOpen(false);
      });
      window.addEventListener('resize', () => { if (window.innerWidth > 960 && !menu.hidden) setOpen(false); });
    }
  }

  /* ---------- Глобальные обработчики ---------- */
  function initGlobalClicks() {
    document.addEventListener('click', (e) => {
      const closer = e.target.closest('[data-close-modal]');
      if (closer) {
        const modal = closer.closest('.modal');
        if (modal) closeModal(modal);
        return;
      }
      const successClose = e.target.closest('[data-success-close]');
      if (successClose) {
        const modal = successClose.closest('.modal');
        if (modal) closeModal(modal);
        // не мешаем переходу по ссылке
        return;
      }

      const authBtn = e.target.closest('[data-open-auth]');
      if (authBtn) {
        if (state.user) { window.location.href = accountUrl(); return; }
        openAuthModal(authBtn);
        return;
      }

      const loginBtn = e.target.closest('[data-account-login]');
      if (loginBtn) { openAuthModal(loginBtn); return; }

      const coursePrimary = e.target.closest('[data-course-primary]');
      if (coursePrimary) {
        const slug = coursePrimary.getAttribute('data-slug');
        const c = COURSE_MAP[slug];
        if (!c) return;
        if (hasAccess(slug)) {
          const done = getProgress(slug, c).completed.length;
          const prog = getProgress(slug, c);
          let lesson = prog.last || 0;
          if (done < c.lessons_count) {
            const firstUndone = c.lesson_list.find((l) => !prog.completed.includes(l.index));
            lesson = firstUndone ? firstUndone.index : 0;
          }
          window.location.href = learnUrl(slug, lesson);
        } else {
          openCheckout({ type: 'subscription', plan: billing, sourceSlug: slug, trigger: coursePrimary });
        }
        return;
      }

      const courseBuy = e.target.closest('[data-course-buy]');
      if (courseBuy) {
        const slug = courseBuy.getAttribute('data-slug');
        if (!COURSE_MAP[slug] || ownsCourse(slug)) return;
        openCheckout({ type: 'course', slug: slug, sourceSlug: slug, trigger: courseBuy });
        return;
      }

      const checkoutBtn = e.target.closest('[data-checkout]');
      if (checkoutBtn) {
        const type = checkoutBtn.getAttribute('data-checkout');
        if (type === 'subscription') {
          const pageSlug = currentCourseSlug();
          openCheckout({ type: 'subscription', plan: billing, sourceSlug: pageSlug, trigger: checkoutBtn });
        } else if (type === 'course') {
          const slug = checkoutBtn.getAttribute('data-course');
          if (slug) openCheckout({ type: 'course', slug: slug, sourceSlug: slug, trigger: checkoutBtn });
        }
        return;
      }

      const upgrade = e.target.closest('[data-account-upgrade]');
      if (upgrade) {
        openCheckout({ type: 'subscription', plan: billing, sourceSlug: null, trigger: upgrade });
        return;
      }
      const cancel = e.target.closest('[data-account-cancel]');
      if (cancel) {
        openConfirm({
          title: 'Отменить подписку?',
          text: 'Доступ ко всем курсам по подписке закроется сразу. Купленные навсегда курсы и прогресс уроков останутся с тобой. Демо-режим: отмена действует сразу, без ожидания конца периода.',
          confirmLabel: 'Да, отменить подписку',
          cancelLabel: 'Оставить подписку',
          danger: true,
          trigger: cancel,
          onConfirm: cancelSubscription,
        });
        return;
      }
      const reset = e.target.closest('[data-account-reset]');
      if (reset) {
        openConfirm({
          title: 'Сбросить демо-данные?',
          text: 'Будут удалены аккаунт, подписка, покупки и прогресс уроков в этом браузере. Это действие нельзя отменить.',
          confirmLabel: 'Сбросить всё',
          cancelLabel: 'Оставить как есть',
          danger: true,
          trigger: reset,
          onConfirm: resetAccount,
        });
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && activeModals.length) {
        e.preventDefault();
        closeTopModal();
        return;
      }
      if (e.key === 'Tab' && activeModals.length) {
        const modal = activeModals[activeModals.length - 1];
        const dialog = $('.modal-dialog', modal);
        if (!dialog) return;
        const list = focusableIn(dialog);
        if (!list.length) { e.preventDefault(); dialog.focus(); return; }
        const first = list[0]; const last = list[list.length - 1];
        const active = document.activeElement;
        if (e.shiftKey) {
          if (active === first || !dialog.contains(active)) { e.preventDefault(); last.focus(); }
        } else if (active === last || !dialog.contains(active)) {
          e.preventDefault(); first.focus();
        }
      }
    });
  }

  function currentCourseSlug() {
    const primary = $('[data-course-primary]');
    return primary ? primary.getAttribute('data-slug') : null;
  }

  /* ---------- Публичный API для learn.js ---------- */
  window.Kursor = {
    data: DATA,
    courses: COURSES,
    courseMap: COURSE_MAP,
    sub: SUB,
    getState: () => state,
    saveState,
    hasActiveSub,
    ownsCourse,
    hasAccess,
    getProgress,
    escapeHtml: esc,
    formatPrice: nbspPrice,
    formatDate,
    toast,
    openModal,
    closeModal,
    openCheckout,
    accountUrl,
    courseUrl,
    learnUrl,
    firstName,
    BASE,
    coursesHashHref,
    refreshAccount: renderAccount,
  };

  /* ---------- Старт ---------- */
  function init() {
    injectModals();
    initHeader();
    initReveal();
    initHeroSpot();
    initBilling();
    initCatalog();
    initFaq();
    initProgram();
    initCheckoutForm();
    initAuthForm();
    initConfirm();
    initGlobalClicks();
    syncChrome();
    syncCoursePage();
    renderAccount();

    window.addEventListener('storage', (e) => {
      if (e.key !== STORAGE_KEY) return;
      state = loadState();
      syncChrome();
      syncCoursePage();
      renderAccount();
      document.dispatchEvent(new CustomEvent('kursor:statechange', { detail: state }));
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
