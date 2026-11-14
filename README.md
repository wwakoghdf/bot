# «Школьный тренажёр»

Небольшое Flask-приложение «Школьный тренажёр». Пользователь выбирает класс, предмет и тему и переходит на экран будущей тренировки. Задания и проверка ответов пока не входят в основной пользовательский сценарий.

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```

Откройте <http://127.0.0.1:5000>.

## API

- `GET /api/subjects` — список предметов.
- `GET /api/topics?subject=math&class=5` — темы выбранного предмета и класса; класс принимает значения от 1 до 11.
- `GET /api/quiz?subject=math&topic=fractions&limit=10` — вопросы без правильных ответов.
- `POST /api/check` — проверить ответы. Тело: `{ "answers": [{"question_id": "...", "answer": "..."}] }`.
