const $ = s => document.querySelector(s);
let selectedSubject = null, selectedTopic = null, schoolClass = 1;
let questions = [], index = 0, answers = [], score = 0;
const ALL_TOPICS = '__all__';

function state(msg, error = false) {
  $('#status').textContent = msg || '';
  $('#status').style.color = error ? '#c53843' : '#778198';
}

async function loadSubjects() {
  try {
    state('Загрузка предметов…');
    const r = await fetch(`/api/subjects?class=${Number($('#school-class').value)}`);
    if (!r.ok) throw Error();
    const data = await r.json();
    if (!data.some(s => s.id === selectedSubject)) {
      selectedSubject = null;
      selectedTopic = null;
      $('#topics').innerHTML = '';
      $('#start').disabled = true;
    }
    $('#subjects').innerHTML = data.map(s => `<div class="subject${s.id === selectedSubject ? ' active' : ''}" data-id="${s.id}"><span class="icon" style="color:${s.color}">${s.icon}</span><b>${s.name}</b></div>`).join('');
    state('');
    document.querySelectorAll('.subject').forEach(el => el.onclick = () => {
      document.querySelectorAll('.subject').forEach(x => x.classList.remove('active'));
      el.classList.add('active');
      selectedSubject = el.dataset.id;
      selectedTopic = null;
      $('#start').disabled = true;
      loadTopics();
    });
    if (selectedSubject) loadTopics();
  } catch (e) {
    state('Не удалось загрузить предметы. Обновите страницу.', true);
  }
}

async function loadTopics() {
  try {
    state('Загрузка тем…');
    schoolClass = Number($('#school-class').value);
    const r = await fetch(`/api/topics?subject=${encodeURIComponent(selectedSubject)}&class=${schoolClass}`);
    if (!r.ok) throw Error();
    const data = await r.json();
    if (!data.some(t => t.id === selectedTopic) && selectedTopic !== ALL_TOPICS) selectedTopic = null;
    $('#topics').innerHTML = data.length
      ? `<div class="topic all-topics${selectedTopic === ALL_TOPICS ? ' active' : ''}" data-id="${ALL_TOPICS}" title="Тренировка охватит все доступные темы предмета">✦ Все темы предмета</div>` + data.map(t => `<div class="topic${t.id === selectedTopic ? ' active' : ''}" data-id="${t.id}" title="${t.description || ''}">${t.name}</div>`).join('')
      : '<span class="muted">Для этого класса тем нет.</span>';
    state('');
    $('#question-count-field').classList.toggle('hidden', !data.length);
    $('#start').disabled = !selectedTopic;
    document.querySelectorAll('.topic').forEach(el => el.onclick = () => {
      document.querySelectorAll('.topic').forEach(x => x.classList.remove('active'));
      el.classList.add('active');
      selectedTopic = el.dataset.id;
      $('#start').disabled = false;
    });
  } catch (e) {
    state('Не удалось загрузить темы.', true);
  }
}

async function startQuiz() {
  schoolClass = Number($('#school-class').value);
  const subjectName = document.querySelector('.subject.active b').textContent;
  const activeTopic = document.querySelector('.topic.active');
  const topicName = activeTopic ? activeTopic.textContent : '';
  const topicParam = selectedTopic && selectedTopic !== ALL_TOPICS ? `&topic=${encodeURIComponent(selectedTopic)}` : '';
  const requestedCount = Number($('#question-count').value) || 100;
  const historyKey = `quiz-seen:${schoolClass}:${selectedSubject}:${selectedTopic || ALL_TOPICS}`;
  let seenIds = [];
  try { seenIds = JSON.parse(localStorage.getItem(historyKey) || '[]'); } catch (e) { seenIds = []; }
  const excludeParam = seenIds.length ? `&exclude=${encodeURIComponent(seenIds.join(','))}` : '';
  const r = await fetch(`/api/quiz?subject=${encodeURIComponent(selectedSubject)}${topicParam}&class=${schoolClass}&limit=${requestedCount}${excludeParam}`);
  if (!r.ok) throw Error('Не удалось получить задания');
  questions = await r.json();
  if (questions.length) {
    const used = new Set(seenIds);
    questions.forEach(q => used.add(q.id));
    try { localStorage.setItem(historyKey, JSON.stringify([...used].slice(-500))); } catch (e) { /* Storage can be disabled; server-side randomization still applies. */ }
  }
  if (!questions.length) {
    state('Для выбранного предмета или темы пока нет заданий. Попробуйте другую тему или класс.', true);
    return;
  }
  index = 0;
  answers = [];
  score = 0;
  $('#selected-subject-label').textContent = `Предмет: ${subjectName}`;
  $('#selected-class-label').textContent = `Класс: ${schoolClass}`;
  const topicLabel = selectedTopic === ALL_TOPICS ? 'Все темы предмета' : (topicName ? `Тема: ${topicName}` : 'Все темы');
  $('#selected-topic-label').textContent = `${topicLabel} · ${questions[0].difficulty_label || 'уровень ' + schoolClass}`;
  $('#quiz-context').textContent = `Уровень заданий: ${questions[0].difficulty_label || 'класс ' + schoolClass}`;
  $('#setup').classList.add('hidden');
  $('#quiz').classList.remove('hidden');
  renderQuestion();
}

function renderQuestion() {
  const q = questions[index];
  $('#progress').textContent = `Вопрос ${index + 1} из ${questions.length}`;
  $('#score').textContent = `${score} баллов`;
  $('#bar').style.width = `${index / questions.length * 100}%`;
  $('#question').textContent = q.text;
  $('#options').innerHTML = q.options.map(o => `<button class="option">${o}</button>`).join('');
  $('#next').textContent = index === questions.length - 1 ? 'Завершить тренировку' : 'Ответить';
  $('#next').disabled = true;
  document.querySelectorAll('.option').forEach((el, i) => el.onclick = () => {
    document.querySelectorAll('.option').forEach(x => x.classList.remove('selected'));
    el.classList.add('selected');
    answers[index] = { question_id: q.id, answer: q.options[i] };
    $('#next').disabled = false;
  });
}

async function next() {
  if (index < questions.length - 1) {
    index++;
    renderQuestion();
    return;
  }
  const r = await fetch('/api/check', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ answers })
  });
  if (!r.ok) throw Error('Не удалось проверить ответы');
  const data = await r.json();
  score = data.score;
  $('#quiz').classList.add('hidden');
  $('#result').classList.remove('hidden');
  $('#result-title').textContent = `Результат: ${score} из ${data.total}`;
  $('#result-text').textContent = 'Тренировка завершена!';
  $('#review').innerHTML = data.results.map(x => `<p>${x.correct ? '✅ Верно' : `❌ Правильный ответ: ${x.correct_answer}`}<br>${x.explanation}</p>`).join('');
}

$('#school-class').onchange = () => {
  selectedTopic = null;
  $('#start').disabled = true;
  loadSubjects();
};
$('#start').onclick = () => startQuiz().catch(() => state('Не удалось загрузить тренировку.', true));
$('#next').onclick = () => next().catch(() => state('Не удалось проверить ответы. Попробуйте ещё раз.', true));
$('#back-setup').onclick = () => {
  $('#quiz').classList.add('hidden');
  $('#setup').classList.remove('hidden');
};
loadSubjects();
