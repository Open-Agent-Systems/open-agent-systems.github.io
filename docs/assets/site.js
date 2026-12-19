const layers = [...document.querySelectorAll('.architecture-layer')];
const journeys = [...document.querySelectorAll('.journey-choice')];
const stepper = document.querySelector('.journey-stepper');
const architectureMap = document.querySelector('.architecture-map');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let selectedDomain = null;
function inspectDomain(id, moveFocus = false) {
  selectedDomain = id;
  document.querySelector('.explorer-reset').hidden = id === null;
  document.querySelector('.capability-inspector').scrollTop = 0;
  const selected = layers.find(layer => layer.dataset.domain === id);
  const related = selected?.dataset.related.split(',') || [];
  architectureMap.classList.toggle('is-exploring', Boolean(selected));
  updateGoalPath(id);
  for (const layer of layers) {
    const active = layer === selected;
    layer.classList.toggle('is-open', active);
    layer.classList.toggle('is-related', related.includes(layer.dataset.domain));
    layer.querySelector('.layer-select').setAttribute('aria-expanded', String(active));
    document.getElementById(`insight-${layer.dataset.domain}`).hidden = !active;
  }
  document.querySelector('.inspector-welcome').hidden = Boolean(selected);
  if (moveFocus && selected) {
    const button = selected.querySelector('.layer-select');
    button.focus({preventScroll:true});
    document.querySelector('.capability-inspector').scrollIntoView({behavior:reducedMotion.matches?'instant':'smooth',block:'nearest'});
  }
}
for (const layer of layers) {
  layer.querySelector('.layer-select').addEventListener('click', () => inspectDomain(selectedDomain === layer.dataset.domain ? null : layer.dataset.domain, matchMedia('(max-width:960px)').matches));
  document.querySelector(`[data-close="${layer.dataset.domain}"]`).addEventListener('click', () => {inspectDomain(null);layer.querySelector('.layer-select').focus({preventScroll:true});});
  layer.addEventListener('keydown', event => {if(event.key==='Escape' && selectedDomain===layer.dataset.domain){event.preventDefault();inspectDomain(null);layer.querySelector('.layer-select').focus({preventScroll:true});}});
}
document.querySelector('.capability-inspector').addEventListener('keydown',event=>{if(event.key==='Escape' && selectedDomain!==null){const id=selectedDomain;inspectDomain(null);document.querySelector(`[data-layer="${id}"]`).focus({preventScroll:true});}});
for (const button of document.querySelectorAll('.related-capability')) button.addEventListener('click', () => inspectDomain(button.dataset.target,true));
const scenarioSteps = journeys.map(button => JSON.parse(button.dataset.steps));
const progress = journeys.map(() => ({step: 0, choice: null, approved: false}));
let scenario = 0;
let currentSteps = scenarioSteps[0];
let currentStep = 0;
const timeline = stepper.querySelector('.timeline');
const thread = stepper.querySelector('.thread');
const previousStep = stepper.querySelector('.previous-step');
const nextStep = stepper.querySelector('.next-step');
const dialogue = JSON.parse(stepper.dataset.dialogue);
const statusBar = document.querySelector('.demo-status');
const receipts = JSON.parse(statusBar.dataset.receipts);

function textElement(tag, text) {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
}

function renderStatus() {
  progress.forEach(({step, approved, choice}, index) => {
    const status = journeys[index].querySelector('small');
    status.textContent = approved ? receipts[index][choice] : (step + 1) + ' / ' + scenarioSteps[index].length;
    status.classList.toggle('confirmed', approved);
  });
  statusBar.hidden = false;
}

function renderJourney() {
  const [domain, , description, owner, proof] = currentSteps[currentStep];
  progress[scenario].step = currentStep;
  renderStatus();
  timeline.replaceChildren();
  currentSteps.forEach(([, stepTitle], index) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.append(textElement('span', String(index + 1)), stepTitle);
    if (index === currentStep) button.setAttribute('aria-current', 'step');
    button.addEventListener('click', () => {
      currentStep = index;
      renderJourney();
      timeline.querySelector('[aria-current]').focus({preventScroll:true});
    });
    timeline.append(button);
  });

  thread.replaceChildren();
  const messages = dialogue[scenario][currentStep];
  for (let i = 0; i < messages.length; i += 2) {
    const message = document.createElement('article');
    message.append(textElement('strong', messages[i]), textElement('p', messages[i + 1]));
    thread.append(message);
  }
  const assignment = document.createElement('details');
  assignment.append(textElement('summary', stepper.dataset.owner + ' · ' + owner), textElement('p', description));
  thread.append(assignment);
  stepper.querySelectorAll('.exhibit').forEach((el, i) => el.hidden = i !== scenario);
  stepper.querySelector('.evidence details').open = scenario === 2;
  stepper.querySelector('.step-proof').textContent = proof;
  stepper.querySelectorAll('.source-list').forEach((el, i) => el.hidden = i !== scenario);
  const last = currentStep === currentSteps.length - 1;
  previousStep.disabled = currentStep === 0;
  nextStep.disabled = last;
  stepper.querySelector('output').textContent = (currentStep + 1) + ' / ' + currentSteps.length;
  review.hidden = !last;
  if (last) renderReview();
  domainLink.dataset.domain = domain;
  domainLink.hidden = false;
}

previousStep.addEventListener('click', () => {
  currentStep--;
  renderJourney();
  if (previousStep.disabled) nextStep.focus({preventScroll:true});
});
nextStep.addEventListener('click', () => {
  currentStep++;
  renderJourney();
  if (nextStep.disabled) {
    const target = progress[scenario].approved ? proceed : options[0];
    target.focus();
    review.scrollIntoView({block:'nearest'});
  }
});

const review = document.querySelector('.review');
const results = review.querySelector('[role="status"]');
const options = [...review.querySelectorAll('.comparison button')];
const approve = review.querySelector('.approve');
const retry = review.querySelector('.retry');
const proceed = review.querySelector('.continue');
const draft = document.querySelector('[data-drafts]');
const drafts = JSON.parse(draft.dataset.drafts);
const domainLink = document.querySelector('#about .show-domain');
const reviews = JSON.parse(review.dataset.reviews);

function renderReview() {
  const labels = reviews[scenario];
  const {choice, approved} = progress[scenario];
  review.querySelector('h3').textContent = labels[0];
  options.forEach((option, index) => {
    option.textContent = labels[index + 1];
    option.disabled = approved;
    option.setAttribute('aria-pressed', String(index === choice));
  });
  results.textContent = choice === null ? '' : labels[choice + 3];
  if (approved) results.textContent += ' ' + labels[6];
  approve.textContent = labels[5];
  approve.disabled = choice === null;
  approve.hidden = approved;
  retry.textContent = labels[7];
  retry.hidden = !approved;
  proceed.hidden = !approved;
  renderStatus();
  proceed.textContent = journeys[scenario].dataset.action + ' →';
}
options.forEach((option, index) => option.addEventListener('click', () => {
  progress[scenario].choice = index;
  renderReview();
}));
approve.addEventListener('click', () => {
  if (scenario === 0) progress[1] = {step: 0, choice: null, approved: false};
  progress[scenario].approved = true;
  renderReview();
  proceed.focus();
});
proceed.addEventListener('click', () => {
  const target = journeys[(scenario + 1) % journeys.length];
  showJourney(target);
  target.focus();
});
retry.addEventListener('click', () => {
  if (scenario === 0) progress[1] = {step: 0, choice: null, approved: false};
  progress[scenario].choice = null;
  progress[scenario].approved = false;
  renderReview();
  options[0].focus();
});
document.querySelector('.explorer-reset').addEventListener('click', () => inspectDomain(null));

function showJourney(journey) {
  journeys.forEach(item => item.setAttribute('aria-pressed', String(item === journey)));
  document.getElementById('journey-description').textContent = journey.dataset.description;
  const next = journeys.indexOf(journey);
  if (scenario !== next) stepper.querySelector('details').open = false;
  scenario = next;
  document.querySelector('#about .architecture-head h2').textContent = journey.dataset.title;
  document.querySelector('#about .architecture-head>p:last-child').textContent = journey.dataset.intro;
  draft.hidden = scenario !== 1 || !progress[0].approved;
  draft.textContent = draft.hidden ? '' : drafts[progress[0].choice];
  currentSteps = scenarioSteps[scenario];
  currentStep = progress[scenario].step;
  renderJourney();
}
journeys.forEach(item => item.addEventListener('click', () => showJourney(item)));
document.querySelector('.demo-reset').addEventListener('click', () => {
  progress.forEach(item => Object.assign(item, {step:0, choice:null, approved:false}));
  stepper.querySelector('details').open = false;
  showJourney(journeys[0]);
});
document.querySelector('.journey-choices').hidden = false;
stepper.hidden = false;
showJourney(journeys[0]);

const goals = [...document.querySelectorAll('.goals button')];
const goalPath = document.querySelector('.goal-path');
let goalIndex = -1;

function updateGoalPath(id) {
  if (goalIndex >= 0 && !scenarioSteps[goalIndex].some(([domain]) => String(domain) === id)) goalIndex = -1;
  goals.forEach((button, i) => button.setAttribute('aria-pressed', String(i === goalIndex + 1)));
  goalPath.hidden = goalIndex < 0;
  goalPath.replaceChildren();
  layers.forEach(layer => layer.classList.remove('in-path'));
  if (goalIndex < 0) return;
  scenarioSteps[goalIndex].forEach(([domain, title], index) => {
    const step = textElement('button', title);
    step.type = 'button';
    step.prepend(textElement('span', index + 1));
    if (String(domain) === id) step.setAttribute('aria-current', 'step');
    step.addEventListener('click', () => {
      inspectDomain(String(domain));
      goalPath.querySelector('[aria-current]').focus({preventScroll:true});
    });
    goalPath.append(step);
    layers.find(layer => layer.dataset.domain === String(domain)).classList.add('in-path');
  });
}
goals.forEach((button, index) => button.addEventListener('click', () => {
  goalIndex = index - 1;
  inspectDomain(goalIndex < 0 ? null : String(scenarioSteps[goalIndex][0][0]));
}));
document.querySelector('.goals').hidden = false;
document.querySelector('.start-case').addEventListener('click', event => {
  if (!event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) selectView(2);
});

for (const link of document.querySelectorAll('.insight-links a')) {
  link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const domain = Number(selectedDomain);
    if (link.hash === '#architecture') {
      selectView(1);
      selectComponent(domainComponents[domain]);
      return;
    }
    const target = goalIndex >= 0 ? goalIndex : scenarioSteps.findIndex(steps => steps.some(([id]) => id === domain));
    progress[target].step = scenarioSteps[target].findIndex(([id]) => id === domain);
    showJourney(journeys[target]);
    document.querySelector('.more-cases').open = true;
    selectView(2);
    requestAnimationFrame(() => document.querySelector('.more-cases').scrollIntoView({block:'start'}));
  });
}

// Reflect the reader's location without moving focus or changing navigation history.
const sectionLinks = [...document.querySelectorAll('.header-nav a')];
const navSections = sectionLinks.map(link => document.querySelector(link.hash));
const switcher = document.querySelector('.view-switch');
const tabs = [...switcher.querySelectorAll('[role="tab"]')];
const panels = tabs.map(tab => document.getElementById(tab.getAttribute('aria-controls')));

function selectView(index) {
  tabs.forEach((tab, i) => {
    const selected = i === index;
    tab.setAttribute('aria-selected', String(selected));
    tab.tabIndex = selected ? 0 : -1;
    panels[i].hidden = !selected;
  });
  updateSectionNavigation();
}

function activateTab(index) {
  selectView(index);
  tabs[index].focus({preventScroll: true});
  history.replaceState(history.state, '', '#' + panels[index].id);
}

tabs.forEach((tab, index) => {
  const panel = panels[index];
  panel.setAttribute('role', 'tabpanel');
  panel.setAttribute('aria-labelledby', tab.id);
  tab.addEventListener('click', () => activateTab(index));
  tab.addEventListener('keydown', event => {
    const targets = {
      ArrowLeft: (index + tabs.length - 1) % tabs.length,
      ArrowRight: (index + 1) % tabs.length,
      Home: 0,
      End: tabs.length - 1,
    };
    if (!Object.hasOwn(targets, event.key)) return;
    event.preventDefault();
    activateTab(targets[event.key]);
  });
});

for (const link of document.querySelectorAll('.show-domain')) {
  link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    selectView(0);
    inspectDomain(link.dataset.domain);
  });
}

function restoreView() {
  const index = panels.findIndex(panel => '#' + panel.id === location.hash);
  if (index < 0) return;
  selectView(index);
  panels[index].scrollIntoView({behavior: 'instant'});
}

let navFrame = false;
function updateSectionNavigation() {
  const threshold = document.querySelector('.site-header').offsetHeight + 64;
  let active = -1;
  navSections.forEach((section, index) => { if (!section.hidden && section.getBoundingClientRect().top <= threshold + 32) active = index; });
  sectionLinks.forEach((link, index) => {
    if (index === active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
  navFrame = false;
}
addEventListener('scroll', () => {
  if (!navFrame) { navFrame = true; requestAnimationFrame(updateSectionNavigation); }
}, {passive: true});
addEventListener('resize', updateSectionNavigation);
switcher.hidden = false;
selectView(0);
restoreView();
addEventListener('hashchange', restoreView);

// Mobile navigation keeps ordinary links usable when JavaScript is unavailable.
const siteHeader = document.querySelector('.site-header');
const menuToggle = document.querySelector('.menu-toggle');
const mobileNavigation = matchMedia('(max-width:960px)');
siteHeader.classList.add('nav-ready');
menuToggle.hidden = false;
let sectionWhenMenuOpened;
function setMenuOpen(open, returnFocus = false) {
  if (open) sectionWhenMenuOpened = currentLanguageSection();
  siteHeader.classList.toggle('menu-open', open);
  menuToggle.setAttribute('aria-expanded', String(open));
  menuToggle.querySelector('span').textContent = open ? menuToggle.dataset.closeLabel : menuToggle.dataset.openLabel;
  if (returnFocus) menuToggle.focus();
  updateSectionNavigation();
}
menuToggle.addEventListener('click', () => setMenuOpen(menuToggle.getAttribute('aria-expanded') !== 'true'));
siteHeader.addEventListener('keydown', event => {
  if (event.key === 'Escape' && siteHeader.classList.contains('menu-open')) {setMenuOpen(false, true);}
});
sectionLinks.forEach(link => link.addEventListener('click', () => {
  if (mobileNavigation.matches) setMenuOpen(false, true);
}));
document.addEventListener('click', event => {
  if (!siteHeader.contains(event.target) && siteHeader.classList.contains('menu-open')) setMenuOpen(false);
});
mobileNavigation.addEventListener('change', () => setMenuOpen(false));

siteHeader.addEventListener('focusout', event => {
  if (siteHeader.classList.contains('menu-open') && !siteHeader.contains(event.relatedTarget)) setMenuOpen(false);
});

// Keep the reader's section even if opening the mobile menu shifts the viewport.
function currentLanguageSection() {
  updateSectionNavigation();
  const active = document.querySelector('.header-nav [aria-current]');
  const fromUrl = sectionLinks.find(link => link.hash === location.hash);
  const panel = panels.find(item => !item.hidden);
  const hash = '#' + panel.id;
  if (active?.hash === '#explore' || (location.hash === hash && switcher.getBoundingClientRect().top < innerHeight && panel.getBoundingClientRect().bottom > siteHeader.offsetHeight)) {
    return hash;
  }
  return active?.hash || fromUrl?.hash || '';
}
for (const link of document.querySelectorAll('.languages a')) {
  link.addEventListener('click', () => {
    link.hash = siteHeader.classList.contains('menu-open') ? sectionWhenMenuOpened : currentLanguageSection();
  });
}

// Connections use component IDs, independent of their visual order in the zones.
const diagram = document.querySelector('.system-diagram');
const topology = diagram.querySelector('.topology');
const connections = diagram.querySelector('.connections g');
const details = [...diagram.querySelectorAll('.component-detail article')];
const components = details.map(article => topology.querySelector('[aria-controls="' + article.id + '"]'));
const routes = [...diagram.querySelectorAll('.routes button')];
const controls = diagram.querySelector('.trace-controls');
const back = controls.querySelector('.trace-back');
const forward = controls.querySelector('.trace-next');
const slider = controls.querySelector('input');
const returns = JSON.parse(diagram.dataset.returns);
const componentDomains = [0, 1, 6, 5, 3, 3, 5, 0, 5, 4, 6, 5];
const domainComponents = [0, 1, 1, 4, 9, 8, 10, 5];
const fields = ['small', 'dd:first-of-type', 'p', 'dd:last-of-type'];
const originalDetails = details.map(article => fields.map(selector => article.querySelector(selector).textContent));
const names = details.map(article => article.querySelector('h3').textContent);
const edges = [
  [0,7], [7,1], [1,8,'policy'], [1,10], [10,2], [10,3],
  [2,5], [3,6], [1,9], [9,4], [10,11,'policy'], [5,11,'policy'], [6,11,'policy']
];

// The same component can handle both a request and the returning evidence.
function queryPath(worker, source, evidence) {
  return [
    [0], [7], [1], [8], [1,3], [10], [worker], [source], [worker,evidence],
    [10,4], [1,2], [9], [4]
  ];
}
const paths = [
  [],
  queryPath(2, 5, 0),
  queryPath(3, 6, 1),
  [[0], [7], [1], [8,5], [1,6], [9,7], [4,8]]
];
let routeIndex = 0;
let traceStep = 0;
let activeNode = 1;
const sameEdge = (a, b, x, y) => (a === x && b === y) || (a === y && b === x);

function drawConnections() {
  if (!topology.clientWidth) return;
  const bounds = topology.getBoundingClientRect();
  const boxes = components.map(button => button.getBoundingClientRect());
  const route = paths[routeIndex];
  const previous = route[traceStep - 1]?.[0];
  connections.replaceChildren();
  for (const [from, to, type] of edges) {
    const a = boxes[from];
    const b = boxes[to];
    const horizontal = Math.abs(a.left - b.left) > Math.abs(a.top - b.top);
    const dx = Math.sign(b.left - a.left);
    const dy = Math.sign(b.top - a.top);
    // Leave room for the operations label above the dispatcher on small screens.
    const offset = to === 10 && from === 1 && innerWidth <= 700 ? b.width * 0.29 : 0;
    const x = a.left - bounds.left + a.width / 2 + offset;
    const y = a.top - bounds.top + a.height / 2;
    const u = b.left - bounds.left + b.width / 2 + offset;
    const v = b.top - bounds.top + b.height / 2;
    const line = document.createElementNS(connections.namespaceURI, 'path');
    const start = horizontal ? [x + dx * a.width / 2, y] : [x, y + dy * a.height / 2];
    const end = horizontal ? [u - dx * b.width / 2, v] : [u, v - dy * b.height / 2];
    line.setAttribute('d', 'M' + start.join(' ') + ' L' + end.join(' '));
    if (type) line.classList.add(type);
    const current = sameEdge(from, to, previous, activeNode);
    const index = route.findIndex(([id], i) => i > 0 && sameEdge(from, to, route[i - 1][0], id));
    const linked = from === activeNode || to === activeNode;
    if (routeIndex ? index >= 0 : linked) line.classList.add('on-route');
    const reverse = current ? activeNode === from : index > 0 && route[index][0] === from;
    line.setAttribute(reverse ? 'marker-start' : 'marker-end', 'url(#flow-arrow)');
    connections.append(line);
    if (current) {
      const pulse = line.cloneNode();
      pulse.removeAttribute('marker-start');
      pulse.removeAttribute('marker-end');
      pulse.classList.add('moving');
      if (reverse) pulse.classList.add('reverse');
      connections.append(pulse);
    }
  }
}

function renderDiagram() {
  const route = paths[routeIndex];
  const step = route[traceStep];
  const neighbors = diagram.querySelector('.neighbors');
  const linked = edges.filter(([a,b]) => a === activeNode || b === activeNode)
    .map(([a,b]) => a === activeNode ? b : a);
  neighbors.replaceChildren();
  for (const id of linked) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = names[id] + ' ↗';
    button.addEventListener('click', () => {
      selectComponent(id);
      components[id].focus();
    });
    neighbors.append(button);
  }
  routes.forEach((button, i) => button.setAttribute('aria-pressed', String(routeIndex === i)));
  components.forEach((button, i) => {
    button.setAttribute('aria-pressed', String(activeNode === i));
    button.classList.toggle('on-route', routeIndex ? route.some(([id]) => id === i) : linked.includes(i));
    details[i].hidden = activeNode !== i;
  });
  const article = details[activeNode];
  const values = step?.[1] === undefined ? originalDetails[activeNode] : returns[step[1]];
  fields.forEach((selector, i) => article.querySelector(selector).textContent = values[i]);
  diagram.querySelector('.show-domain').dataset.domain = componentDomains[activeNode];
  controls.hidden = !routeIndex;
  if (step) {
    slider.max = route.length;
    slider.value = traceStep + 1;
    slider.setAttribute('aria-valuetext', names[activeNode] + ' · ' + values[0]);
    controls.querySelector('output').textContent = (traceStep + 1) + ' / ' + route.length + ' · ' + values[0];
    back.disabled = traceStep === 0;
    forward.textContent = traceStep === route.length - 1 ? forward.dataset.replay + ' ↺' : forward.dataset.next + ' →';
  }
  drawConnections();
}

function trace(index) {
  traceStep = index;
  activeNode = paths[routeIndex][index][0];
  renderDiagram();
}

function selectComponent(id) {
  const index = paths[routeIndex].findIndex(([node]) => node === id);
  if (index >= 0) return trace(index);
  routeIndex = 0;
  activeNode = id;
  renderDiagram();
}
components.forEach((button, i) => button.addEventListener('click', () => selectComponent(i)));
routes.forEach((button, i) => button.addEventListener('click', () => {
  routeIndex = i;
  if (i) trace(0);
  else selectComponent(1);
}));
slider.addEventListener('input', () => trace(slider.valueAsNumber - 1));
back.addEventListener('click', () => trace(traceStep - 1));
forward.addEventListener('click', () => trace((traceStep + 1) % paths[routeIndex].length));
document.querySelector('.show-component').addEventListener('click', event => {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  selectView(1);
  selectComponent(domainComponents[domainLink.dataset.domain]);
});
const diagramObserver = new ResizeObserver(drawConnections);
diagramObserver.observe(topology);
components.forEach(button => diagramObserver.observe(button));
renderDiagram();


const flowNodes = [...document.querySelectorAll('.delivery-map button')];
const flowLines = document.querySelectorAll('.delivery-map [data-pair]');
const flowNote = document.querySelector('.flow-note');
function selectFlowNode(index) {
  const node = flowNodes[index];
  const adjacent = new Set();
  for (const line of flowLines) {
    const pair = line.dataset.pair.split(' ').map(Number);
    const active = pair.includes(index);
    line.classList.toggle('connected', active);
    if (active) pair.forEach(id => adjacent.add(id));
  }
  flowNodes.forEach((button, id) => {
    button.setAttribute('aria-pressed', String(index === id));
    button.classList.toggle('adjacent', adjacent.has(id));
  });
  flowNote.replaceChildren(node.querySelector('svg').cloneNode(true),
    node.querySelector('strong').cloneNode(true), textElement('p',node.dataset.note));
}
flowNodes.forEach((node, i) => node.addEventListener('click', () => selectFlowNode(i)));
selectFlowNode(1);
