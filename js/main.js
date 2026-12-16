/*
 * 이 파일의 기능은 모두 같은 길을 지난다.
 *   사용자 이벤트 → setState(상태 변경) → render○○(화면 업데이트)
 * React 의 useState → 다시 그리기와 같은 흐름을 손으로 짠 것이다.
 */

const TOP_BUTTON_SCROLL_Y = 300; // 이만큼 내리면 「맨 위로」가 나온다
const REVEAL_THRESHOLD = 0.2;    // 요소가 20% 보이면 나타난다
const TYPING_MS = 70;

const $ = (selector) => document.querySelector(selector);

// ---------- 상태 ----------
const state = {
  scene: '',        // 지금 화면 가운데에 있는 장면
  skill: 'game',    // 기술 목록에서 고른 줄
  menuOpen: false,
};

const setState = (changes, render) => {
  Object.assign(state, changes);
  render();
};

// ---------- 점 무대 ----------
// 움직임 줄이기를 켰거나 WebGL 이 없으면 stage 는 null 이고, HTML 의 <img> 가 그대로 보인다
const root = document.documentElement;
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const stage = reducedMotion ? null : createStage($('#stage'));
root.classList.toggle('has-stage', Boolean(stage));

const syncInk = () => stage?.setInk(getComputedStyle(root).getPropertyValue('--ink-rgb'));

// ---------- 장면 ----------
const scenes = [...document.querySelectorAll('[data-scene]')];

const sceneAtCenter = () => {
  const middle = window.innerHeight / 2;
  const passed = scenes.filter((scene) => scene.getBoundingClientRect().top <= middle);
  return (passed.at(-1) ?? scenes[0]).dataset.scene;
};

const renderScene = () => {
  const { scene } = state;
  root.dataset.at = scene; // 연락하기에 닿으면 CSS 가 바탕색을 뒤집는다
  syncInk();
  // 지금 장면이 들어 있는 구역의 메뉴에 표시한다. 첫 화면은 메뉴가 없어 아무것도 안 켜진다
  const section = $(`[data-scene="${scene}"]`).closest('section').id;
  document.querySelectorAll('#site-nav a').forEach((link) => {
    if (link.hash === `#${section}`) link.setAttribute('aria-current', 'true'); // 빈 값이면 화면 읽기 프로그램이 false 로 읽는다
    else link.removeAttribute('aria-current');
  });
  // 실제 작업 화면을 보여 주는 장면에는 점 그림이 없다. 그때 점은 먼지로 흩어진다
  const image = $(`[data-scene="${scene}"] .slot img.active`) ?? $(`[data-scene="${scene}"] .slot img`);
  if (scene === 'contact') stage?.blaze($('#hearth'));
  else if (image) stage?.show(image);
  else stage?.dust();
};

// ---------- 기술 목록 ----------
const skillList = $('#skill-list');

const renderSkill = () => {
  const { skill } = state;
  skillList.querySelectorAll('[data-skill]').forEach((row) => {
    row.querySelector('button').setAttribute('aria-pressed', row.dataset.skill === skill);
  });
  document.querySelectorAll('#skill-slot img').forEach((image) => {
    image.classList.toggle('active', image.dataset.skill === skill);
  });
  if (state.scene === 'skills') renderScene();
};

// 마우스를 올리거나, 누르거나, 키보드로 옮겨 가면 그 줄의 그림으로 바뀐다
['pointerover', 'click', 'focusin'].forEach((type) => {
  skillList.addEventListener(type, ({ target }) => {
    const { skill } = target.closest('[data-skill]')?.dataset ?? {};
    if (skill && skill !== state.skill) setState({ skill }, renderSkill);
  });
});

// ---------- 첫 화면: 타자 효과와 불 ----------
const typed = $('#typed');
const untyped = $('#untyped');
const dragon = $('#dragon');

const breatheFire = () => {
  if (state.scene === 'hero') stage?.breathe();
};

const typeLine = () => {
  if (reducedMotion) return;
  const line = typed.textContent;
  let count = 0;
  const timer = setInterval(() => {
    count += 1;
    typed.textContent = line.slice(0, count);
    untyped.textContent = line.slice(count); // 안 친 글자도 자리를 차지해 화면이 밀리지 않는다
    if (count < line.length) return;
    clearInterval(timer);
    breatheFire();
  }, TYPING_MS);
};

dragon.disabled = !stage;
dragon.addEventListener('click', breatheFire);

// ---------- 햄버거 메뉴 ----------
const header = $('#site-header');
const nav = $('#site-nav');
const menuToggle = $('#menu-toggle');

const renderMenu = () => {
  const { menuOpen } = state;
  nav.classList.toggle('active', menuOpen);
  menuToggle.classList.toggle('active', menuOpen);
  menuToggle.setAttribute('aria-expanded', menuOpen);
  menuToggle.setAttribute('aria-label', menuOpen ? '메뉴 닫기' : '메뉴 열기');
};

menuToggle.addEventListener('click', () => {
  setState({ menuOpen: !state.menuOpen }, renderMenu);
  if (state.menuOpen) nav.querySelector('a').focus(); // 열면 초점이 첫 메뉴로 간다
});

// Tab 으로 머리말을 벗어나면 닫는다. 열린 메뉴가 본문의 초점을 가리지 않게 한다
header.addEventListener('focusout', ({ relatedTarget }) => {
  if (!state.menuOpen || !relatedTarget || header.contains(relatedTarget)) return;
  setState({ menuOpen: false }, renderMenu);
});

document.addEventListener('keydown', ({ key }) => {
  if (key !== 'Escape' || !state.menuOpen) return;
  setState({ menuOpen: false }, renderMenu);
  menuToggle.focus();
});

// 메뉴를 고르면 닫는다. 부드러운 이동은 CSS 의 scroll-behavior 가 한다
document.querySelectorAll('#site-nav a').forEach((link) => {
  link.addEventListener('click', () => setState({ menuOpen: false }, renderMenu));
});

// ---------- 스크롤 ----------
const scrollTopButton = $('#scroll-top');

const renderScroll = () => {
  scrollTopButton.classList.toggle('is-visible', window.scrollY >= TOP_BUTTON_SCROLL_Y);
  const scene = sceneAtCenter();
  if (scene !== state.scene) setState({ scene }, renderScene);
};

window.addEventListener('scroll', renderScroll, { passive: true });
window.addEventListener('resize', renderScroll);
scrollTopButton.addEventListener('click', () => window.scrollTo({ top: 0 }));

// ---------- 스크롤 애니메이션 ----------
// 구역 전체가 아니라 작은 덩어리를 지켜본다. 구역이 화면보다 훨씬 길면 20% 가 영영 안 보일 수 있다
const revealObserver = new IntersectionObserver((entries) => {
  entries.filter(({ isIntersecting }) => isIntersecting).forEach(({ target }) => {
    target.classList.remove('is-waiting');
    revealObserver.unobserve(target);
  });
}, { threshold: REVEAL_THRESHOLD });

const observeReveal = (elements) => {
  elements.forEach((element) => {
    element.classList.add('is-waiting');
    revealObserver.observe(element);
  });
};

// ---------- 시작 ----------
renderScroll();
observeReveal(document.querySelectorAll('.reveal'));
typeLine();
stage?.prepare(document.querySelectorAll('.slot img'));
