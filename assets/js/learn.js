/* =========================================================
   КУРСОР — страница обучения: доступ, уроки, прогресс, сертификат
   ========================================================= */
(function () {
  'use strict';

  const K = window.Kursor;
  if (!K) return;

  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const esc = K.escapeHtml;

  const params = new URLSearchParams(window.location.search);
  const slug = params.get('course') || '';
  const course = slug ? K.courseMap[slug] : null;

  const els = {
    loading: $('#learnLoading'),
    paywall: $('#learnPaywall'),
    paywallTitle: $('#paywallTitle'),
    paywallText: $('#paywallText'),
    paywallSub: $('#paywallSub'),
    paywallBuy: $('#paywallBuy'),
    paywallNote: $('#paywallNote'),
    paywallBack: $('#paywallBack'),
    shell: $('#learnShell'),
    sidebar: $('#learnSidebar'),
    backdrop: $('#lsBackdrop'),
    sidebarModules: $('#lsModules'),
    lsDoneLabel: $('#lsDoneLabel'),
    lsBar: $('#lsBar'),
    courseTitle: $('#learnCourseTitle'),
    topBar: $('#learnTopBar'),
    topCount: $('#learnTopCount'),
    topRight: $('#learnTopRight'),
    back: $('#learnBack'),
    mobileCount: $('#learnMobileCount'),
    mobileOpen: $('[data-open-sidebar]'),
    lessonModule: $('#lessonModule'),
    lessonCounter: $('#lessonCounter'),
    lessonTime: $('#lessonTime'),
    lessonTitle: $('#lessonTitle'),
    lessonLead: $('#lessonLead'),
    lessonCode: $('#lessonCode'),
    lessonPractice: $('#lessonPractice'),
    prev: $('#prevLesson'),
    next: $('#nextLesson'),
    certificate: $('#certificate'),
    certCourse: $('#certCourse'),
    certName: $('#certName'),
    certMeta: $('#certMeta'),
    certDate: $('#certDate'),
    copyBtn: $('[data-copy-code]'),
    main: $('.learn-main'),
  };

  let currentIndex = 0;
  let initialized = false;
  let copyTimer = null;

  if (!els.loading || !els.paywall || !els.shell) return;

  /* ---------- Курс не найден ---------- */
  function showNotFound() {
    els.loading.hidden = true;
    els.shell.hidden = true;
    els.paywall.hidden = false;
    els.paywallTitle.textContent = 'Такой курс не нашёлся';
    els.paywallText.textContent = 'Возможно, ссылка устарела или в адресе опечатка. Загляни в каталог — там все 10 курсов, и каждый открыт по подписке.';
    els.paywallSub.textContent = 'К курсам';
    els.paywallSub.onclick = () => { window.location.href = K.coursesHashHref(); };
    els.paywallBuy.hidden = true;
    els.paywallNote.hidden = true;
    els.paywallBack.href = K.BASE + 'index.html#courses';
    els.paywallBack.textContent = '← На главную';
    els.courseTitle.textContent = 'Курс не найден';
    els.back.href = K.BASE + 'index.html#courses';
    els.back.textContent = '← К каталогу';
    document.title = 'Курс не найден — КУРСОР';
  }

  function totalLessons() { return course.lessons_count; }

  function readInitialIndex() {
    const raw = params.get('lesson');
    const n = raw != null && raw !== '' ? Number(raw) : NaN;
    if (Number.isInteger(n) && n >= 0 && n < totalLessons()) return n;
    const prog = K.getProgress(slug, course);
    if (Number.isInteger(prog.last) && prog.last >= 0 && prog.last < totalLessons()) return prog.last;
    const firstUndone = course.lesson_list.find((l) => !prog.completed.includes(l.index));
    return firstUndone ? firstUndone.index : 0;
  }

  /* ---------- Доступ ---------- */
  function updatePaywall() {
    const c = course;
    els.paywallTitle.textContent = 'Этот курс пока закрыт';
    els.paywallText.textContent = `«${c.title}» открывается по подписке вместе с остальными 9 курсами — 0 ₽ доплат. Или купи этот курс навсегда за ${K.formatPrice(c.price)} ₽.`;
    els.paywallSub.textContent = 'Учиться по подписке — 0 ₽';
    els.paywallBuy.hidden = false;
    els.paywallBuy.textContent = `Купить навсегда за ${K.formatPrice(c.price)} ₽`;
    els.paywallNote.hidden = false;
    els.paywallBack.href = K.courseUrl(slug);
    els.paywallBack.textContent = '← Вернуться к описанию курса';
    els.back.href = K.courseUrl(slug);
    els.back.textContent = '← К курсу';
    els.topBar.style.width = '0%';
    if (K.hasActiveSub()) {
      els.topCount.textContent = '0 / ' + c.lessons_count;
      els.courseTitle.textContent = c.title;
    } else {
      els.topCount.textContent = `${c.price} ₽ или 0 ₽ по подписке`;
      els.topCount.style.fontFamily = 'var(--font-body)';
      els.courseTitle.textContent = c.title;
    }
  }

  /* ---------- Рендер сайдбара ---------- */
  function renderSidebar(doneSet, progPct) {
    const total = totalLessons();
    const groups = [];
    let counter = 0;
    course.modules.forEach((m, mi) => {
      const lessons = [];
      course.lesson_list
        .filter((l) => l.module === mi)
        .forEach((l) => {
          counter += 1;
          lessons.push({ ...l, human: counter });
        });
      groups.push({ title: m.title, mi, lessons });
    });

    els.sidebarModules.innerHTML = groups.map((g) => `
      <div class="ls-module">
        <div class="ls-module-title"><i>${String(g.mi + 1).padStart(2, '0')}</i><span>${esc(g.title)}</span></div>
        ${g.lessons.map((l) => {
          const isDone = doneSet.has(l.index);
          const isCurrent = l.index === currentIndex;
          const stateChar = isDone ? '' : String(l.human).padStart(2, '0');
          return `<button class="ls-lesson${isCurrent ? ' is-current' : ''}${isDone ? ' is-done' : ''}" type="button" data-lesson="${l.index}"${isCurrent ? ' aria-current="true"' : ''}>
            <span class="ls-state" aria-hidden="true">${stateChar}</span>
            <span>${esc(l.title)}</span>
          </button>`;
        }).join('')}
      </div>
    `).join('');

    els.lsDoneLabel.textContent = `Пройдено ${doneSet.size} из ${total}`;
    els.lsBar.style.width = progPct + '%';
    els.topBar.style.width = progPct + '%';
    els.topCount.textContent = `${doneSet.size} / ${total}`;
    els.mobileCount.textContent = `${currentIndex + 1} / ${total}`;
    els.topCount.style.fontFamily = '';
  }

  function lessonMinutes() {
    const total = totalLessons();
    const raw = (course.hours * 60) / total;
    return Math.max(5, Math.round(raw / 5) * 5);
  }

  function renderLesson() {
    const flat = course.lesson_list;
    const total = flat.length;
    const idx = Math.max(0, Math.min(total - 1, currentIndex));
    currentIndex = idx;
    const lesson = flat[idx];
    const prog = K.getProgress(slug, course);
    const doneSet = new Set(prog.completed);
    const pct = Math.round((doneSet.size / total) * 100);
    const module = course.modules[lesson.module];

    renderSidebar(doneSet, pct);

    els.lessonModule.textContent = `Модуль ${lesson.module + 1} · ${module.title}`;
    els.lessonCounter.textContent = `Урок ${idx + 1} из ${total}`;
    els.lessonTime.textContent = `≈ ${lessonMinutes()} мин`;
    els.lessonTitle.textContent = lesson.title;
    els.lessonLead.textContent = lesson.desc;
    els.lessonCode.textContent = lesson.code;
    els.lessonPractice.textContent = lesson.practice;

    els.prev.disabled = idx === 0;
    const isDone = doneSet.has(idx);
    const allDone = doneSet.size === total;
    if (idx === total - 1) {
      if (allDone) {
        els.next.textContent = 'К сертификату ↓';
        els.next.className = 'btn btn-lg btn-done';
      } else {
        els.next.textContent = isDone ? 'Следующий урок →' : 'Завершить курс →';
        els.next.className = 'btn btn-lg ' + (isDone ? 'btn-outline' : 'btn-ink');
      }
    } else if (isDone) {
      els.next.textContent = 'Следующий урок →';
      els.next.className = 'btn btn-lg btn-outline';
    } else {
      els.next.textContent = 'Отметить и продолжить →';
      els.next.className = 'btn btn-lg btn-ink';
    }

    const certVisible = idx === total - 1 && allDone;
    els.certificate.hidden = !certVisible;
    if (certVisible) {
      const lastUpdate = prog.updatedAt || new Date().toISOString();
      els.certCourse.textContent = course.title;
      els.certName.textContent = (K.getState().user && K.getState().user.name) || 'Студент КУРСОР';
      const m = course.modules_count;
      const modWord = (m % 10 === 1 && m % 100 !== 11) ? 'модуль' : (m % 10 >= 2 && m % 10 <= 4 && (m % 100 < 12 || m % 100 > 14) ? 'модуля' : 'модулей');
      els.certMeta.textContent = `${total} из ${total} уроков · ${m} ${modWord}`;
      els.certDate.textContent = `выдан ${K.formatDate(lastUpdate)}`;
    }

    els.topRight.setAttribute('data-count', `${idx + 1} / ${total}`);
    document.title = `${idx + 1}. ${lesson.title} — ${course.short} | КУРСОР`;
    updateUrl(idx);
    if (copyTimer) { window.clearTimeout(copyTimer); copyTimer = null; }
    if (els.copyBtn) els.copyBtn.textContent = 'Копировать';
    closeSidebar();
    if (els.main) els.main.scrollTop = 0;
    window.scrollTo({ top: 0, behavior: 'auto' });
  }

  function updateUrl(idx) {
    try {
      const url = new URL(window.location.href);
      url.searchParams.set('course', slug);
      url.searchParams.set('lesson', String(idx));
      window.history.replaceState({ idx }, '', url.toString());
    } catch (err) { /* noop */ }
  }

  /* ---------- Основной рендер ---------- */
  function render() {
    if (!course) return;
    els.loading.hidden = true;
    els.courseTitle.textContent = course.title;
    if (!initialized) {
      currentIndex = course.lesson_list.some((l) => l.index === readInitialIndex()) ? readInitialIndex() : 0;
      initialized = true;
    }
    if (!K.hasAccess(slug)) {
      els.shell.hidden = true;
      els.paywall.hidden = false;
      updatePaywall();
      return;
    }
    els.paywall.hidden = true;
    els.shell.hidden = false;
    els.topCount.style.fontFamily = '';
    renderLesson();
  }

  /* ---------- Навигация ---------- */
  function goTo(idx) {
    const total = totalLessons();
    if (idx < 0 || idx >= total) return;
    currentIndex = idx;
    renderLesson();
  }

  function markAndAdvance() {
    const total = totalLessons();
    const idx = currentIndex;
    const prog = K.getProgress(slug, course);
    const doneSet = new Set(prog.completed);
    const alreadyDone = doneSet.has(idx);
    const allDoneBefore = doneSet.size === total;

    if (idx === total - 1 && allDoneBefore) {
      els.certificate.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    if (alreadyDone) {
      if (idx < total - 1) goTo(idx + 1);
      return;
    }

    const next = JSON.parse(JSON.stringify(K.getState()));
    if (!next.progress[slug]) next.progress[slug] = { completed: [], last: idx, updatedAt: null };
    const arr = new Set(Array.isArray(next.progress[slug].completed) ? next.progress[slug].completed : []);
    arr.add(idx);
    next.progress[slug] = {
      completed: Array.from(arr).sort((a, b) => a - b),
      last: idx < total - 1 ? idx + 1 : idx,
      updatedAt: new Date().toISOString(),
    };

    const willCompleteAll = next.progress[slug].completed.length === total;
    if (willCompleteAll && idx < total - 1) {
      next.progress[slug].last = total - 1;
    }

    if (willCompleteAll) {
      // Переходим на последний урок, чтобы показать сертификат, либо остаёмся, если он уже последний
      currentIndex = total - 1;
      K.saveState(next); // вызовет render через statechange
      K.toast(`Курс «${course.short}» пройден! Сертификат ждёт ниже 🎉`, 4200);
      window.setTimeout(() => {
        if (els.certificate && !els.certificate.hidden) {
          els.certificate.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      }, 260);
      return;
    }

    const target = idx + 1;
    currentIndex = target;
    K.saveState(next); // statechange → render → renderLesson
    K.toast(`Урок ${idx + 1} пройден. Так держать!`, 2200);
  }

  function initStatic() {
    if (!course) { showNotFound(); return; }

    els.back.href = K.courseUrl(slug);
    els.back.textContent = '← К курсу';
    els.courseTitle.textContent = course.title;
    els.paywallSub.addEventListener('click', () => {
      if (!course) return;
      K.openCheckout({ type: 'subscription', plan: 'monthly', sourceSlug: slug, trigger: els.paywallSub });
    });
    els.paywallBuy.addEventListener('click', () => {
      if (!course) return;
      K.openCheckout({ type: 'course', slug: slug, sourceSlug: slug, trigger: els.paywallBuy });
    });

    els.prev.addEventListener('click', () => { if (currentIndex > 0) goTo(currentIndex - 1); });
    els.next.addEventListener('click', markAndAdvance);

    els.sidebarModules.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-lesson]');
      if (!btn) return;
      const idx = Number(btn.getAttribute('data-lesson'));
      if (Number.isInteger(idx)) goTo(idx);
    });

    if (els.mobileOpen) els.mobileOpen.addEventListener('click', openSidebar);
    $$('[data-close-sidebar]').forEach((b) => b.addEventListener('click', closeSidebar));

    if (els.copyBtn) {
      els.copyBtn.addEventListener('click', () => {
        const text = course.lesson_list[currentIndex] ? course.lesson_list[currentIndex].code : '';
        copyText(text).then((ok) => {
          els.copyBtn.textContent = ok ? 'Скопировано ✓' : 'Не удалось :(';
          if (copyTimer) window.clearTimeout(copyTimer);
          copyTimer = window.setTimeout(() => { els.copyBtn.textContent = 'Копировать'; }, 1800);
        });
      });
    }

    document.addEventListener('kursor:statechange', () => { render(); });
  }

  function openSidebar() {
    if (!els.sidebar) return;
    els.sidebar.classList.add('is-open');
    els.backdrop.classList.add('is-open');
    document.body.classList.add('modal-open');
    const closeBtn = $('.ls-close', els.sidebar);
    if (closeBtn) closeBtn.focus({ preventScroll: true });
  }
  function closeSidebar() {
    if (!els.sidebar) return;
    if (!els.sidebar.classList.contains('is-open')) return;
    els.sidebar.classList.remove('is-open');
    els.backdrop.classList.remove('is-open');
    document.body.classList.remove('modal-open');
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(() => true).catch(() => fallbackCopy(text));
    }
    return Promise.resolve(fallbackCopy(text));
  }
  function fallbackCopy(text) {
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (err) { return false; }
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeSidebar();
  });

  function start() {
    if (!course) { showNotFound(); return; }
    initStatic();
    render();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
