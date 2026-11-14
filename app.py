from flask import Flask, jsonify, render_template, request
import json, random
from pathlib import Path

app = Flask(__name__)
BASE = Path(__file__).parent

def load_json(name):
    return json.loads((BASE / 'data' / name).read_text(encoding='utf-8'))

QUESTIONS = [
    {"id":"m1","subject":"math","topic":"arithmetic","text":"Сколько будет 7 × 8?","options":["54","56","64","48"],"answer":"56","explanation":"7 умножить на 8 равно 56."},
    {"id":"m2","subject":"math","topic":"fractions","text":"Какая дробь равна 1/2?","options":["2/3","3/6","4/5","1/3"],"answer":"3/6","explanation":"Если числитель и знаменатель умножить на 3, получаем 3/6."},
    {"id":"r1","subject":"russian","topic":"grammar","text":"Какой частью речи является слово «быстро»?","options":["Существительное","Глагол","Наречие","Прилагательное"],"answer":"Наречие","explanation":"Наречие отвечает на вопрос «как?» и обозначает признак действия."},
    {"id":"s1","subject":"science","topic":"nature","text":"Что необходимо растениям для фотосинтеза?","options":["Свет","Только песок","Только ветер","Темнота"],"answer":"Свет","explanation":"Растения используют энергию света в процессе фотосинтеза."},
    {"id":"e1","subject":"english","topic":"vocabulary","text":"Как переводится слово “apple”?","options":["Апельсин","Яблоко","Груша","Слива"],"answer":"Яблоко","explanation":"Apple — яблоко."}
]

@app.get('/')
def index():
    return render_template('index.html')

@app.get('/api/subjects')
def subjects():
    return jsonify(load_json('subjects.json'))

@app.get('/api/topics')
def topics():
    subject = request.args.get('subject', '').strip()
    raw_class = request.args.get('class', '1')
    try:
        school_class = int(raw_class)
    except (TypeError, ValueError):
        return jsonify({'error': 'Класс должен быть числом от 1 до 11'}), 400
    if not 1 <= school_class <= 11:
        return jsonify({'error': 'Класс должен быть числом от 1 до 11'}), 400
    if not subject:
        return jsonify({'error': 'Не указан предмет'}), 400
    data = load_json('topics.json').get(subject)
    if data is None:
        return jsonify({'error': 'Предмет не найден', 'topics': []}), 404
    # Возвращаем только темы, доступные для выбранного класса.
    return jsonify([{**topic, 'subject': subject, 'class': school_class} for topic in data
                    if school_class in topic.get('classes', list(range(1, 12)))])

@app.get('/api/quiz')
def quiz():
    subject, topic = request.args.get('subject'), request.args.get('topic')
    try:
        limit = min(max(int(request.args.get('limit', 10)), 1), 20)
    except (TypeError, ValueError):
        return jsonify({'error': 'limit должен быть числом от 1 до 20'}), 400
    valid_subjects = {s['id'] for s in load_json('subjects.json')}
    if subject and subject not in valid_subjects:
        return jsonify({'error': 'Предмет не найден', 'questions': []}), 404
    if topic:
        topic_data = load_json('topics.json').get(subject or '', [])
        if not any(t['id'] == topic for t in topic_data):
            return jsonify({'error': 'Тема не найдена', 'questions': []}), 404
    items = [q for q in QUESTIONS if (not subject or q['subject'] == subject) and (not topic or q['topic'] == topic)]
    random.shuffle(items)
    return jsonify([{k:v for k,v in q.items() if k not in ('answer','explanation')} for q in items[:limit]])

@app.post('/api/check')
def check():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get('answers'), list):
        return jsonify({'error': 'Ожидается JSON с массивом answers'}), 400
    results=[]
    score=0
    for item in payload['answers']:
        if not isinstance(item, dict):
            continue
        q = next((q for q in QUESTIONS if q['id']==item.get('question_id')), None)
        if not q: continue
        correct = item.get('answer') == q['answer']
        score += int(correct)
        results.append({'question_id':q['id'],'correct':correct,'correct_answer':q['answer'],'explanation':q['explanation']})
    return jsonify({'score':score,'total':len(results),'results':results})

if __name__ == '__main__':
    app.run(debug=True)
