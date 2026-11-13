# Ward — Speech Script (Darkhan's slides)
### Canva presentation — Slides 1, 2, 4, 5, 6

---

## Slide 1 — Title

**RU:**
Здравствуйте! Меня зовут Дархан, и вместе с командой — Ерзеном и Бекнуром — мы разбирали систему под названием Ward: автономный ИИ-агент, который ежедневно коучит людей с хроническим заболеванием, в нашем случае — с диабетом. Сегодня мы разберём, какие из десяти когнитивных функций из лекции она реализует, и покажем, почему считаем, что она закрывает все десять — в отличие от большинства реальных систем.

**EN:**
Hello, I'm Darkhan, and together with my team — Yerzen and Beknur — we analyzed a system called Ward: an autonomous AI agent that provides daily coaching for people managing a chronic condition, in our case, diabetes. Today we'll walk through which of the ten cognitive functions from lecture it implements, and show why we believe it covers all ten — unlike most real-world systems.

---

## Slide 2 — What Is Ward?

**RU:**
Итак, что такое Ward? Это предложенный ИИ-агент, который самостоятельно управляет повседневными бытовыми решениями для людей с диабетом второго типа. Пользователи — это люди с диабетом, у которых уже есть непрерывный датчик глюкозы. На входе — показания датчика, фотографии еды, голосовые заметки, данные об активности и сне. На выходе — рекомендации по еде, действия по активности, дневные и недельные планы. Сфера применения — цифровое здоровье и самоуправление хроническими состояниями.

Важный момент: Ward самостоятельно ведёт коучинг по образу жизни, но возможные медицинские аномалии идут по отдельному пути — прямо к врачу.

И это не просто теория — вот реальные цифры из исследования 2025 года на когорте почти в тысячу человек за 33 дня: у здоровых участников время в целевом диапазоне глюкозы выросло с 74.7% до 85.5%; у людей с диабетом 2 типа — с 49.7% до 57.4%; а средний вес снизился на 3.3 фунта. Это реальное, измеримое улучшение, на которое мы опираемся.

**EN:**
So, what is Ward? It's a proposed AI agent that autonomously manages routine lifestyle decisions for people with type 2 diabetes. The users are people managing diabetes who already use a continuous glucose monitor. The inputs are CGM readings, meal photos, voice logs, and activity and sleep data. The outputs are meal suggestions, activity actions, and daily or weekly plans. The domain is consumer digital health and chronic-condition self-management.

One important thing to note: Ward manages lifestyle coaching independently, but possible medical anomalies follow a completely separate pathway — straight to a healthcare professional.

And this isn't just theory — here are real numbers from a 2025 study on a cohort of nearly a thousand people over 33 days: healthy users' time-in-range rose from 74.7% to 85.5%; people with type 2 diabetes went from 49.7% to 57.4%; and average weight dropped by 3.3 pounds. That's a real, measurable improvement we're building on.

---

## Slide 4 — Ward's Cognitive Profile

**RU:**
Дальше — сердце нашего анализа. Мы прогнали Ward через все десять когнитивных функций из лекции: восприятие, внимание, память, представление знаний, обучение, рассуждение, принятие решений, планирование, коммуникацию и самооценку. И по каждой из них — ответ "Да". Все десять функций реализованы. Дальше мои коллеги подробно разберут каждую пару функций — что именно является доказательством, и где честные ограничения.

**EN:**
Next — the core of our analysis. We ran Ward through all ten cognitive functions from lecture: perception, attention, memory, knowledge representation, learning, reasoning, decision-making, planning, communication, and self-evaluation. And for every single one, the answer is "Yes." All ten functions are implemented. My teammates will now walk through each pair of functions in detail — what the actual evidence is, and where the honest limitations are.

---

## Slide 5 — Perception & Attention

**RU:**
Начнём с восприятия. Архитектура Ward объединяет показания датчика глюкозы с фотографиями еды, голосовыми заметками и данными носимых устройств — то есть система воспринимает информацию сразу из нескольких источников. Ограничение здесь честное: если сенсор ошибается или система неправильно распознаёт фото еды, эта ошибка тянется дальше на все остальные функции.

Дальше — внимание. Здесь работает модель значимости, которая отфильтровывает обычные, рутинные колебания глюкозы и выделяет действительно важные события. Ограничение: редкий или ранее не встречавшийся паттерн система может пропустить — она хорошо ловит то, что уже "видела" раньше, но не гарантирует стопроцентного покрытия новых случаев.

**EN:**
Let's start with Perception. Ward's architecture combines CGM readings with meal images, voice logs, and wearable data — so it's genuinely pulling information from multiple sources at once. The honest limitation here: sensor errors or incorrect recognition can affect all the functions that come after it.

Next, Attention. A salience model filters out routine, everyday fluctuations and identifies the events that actually matter. The limitation: a rare or previously unseen pattern may be missed — it's strong at catching what it's already learned, but it can't guarantee full coverage of something genuinely new.

---

## Slide 6 — Memory & Knowledge Representation

**RU:**
Теперь память. Ward хранит предыдущие приёмы пищи, реакции глюкозы на них и результаты прошлых коучинговых советов — то есть у системы есть накопленная история конкретного человека. Ограничение: старая информация может потерять актуальность, если состояние или поведение пользователя меняется — например, после смены лекарств или образа жизни.

И представление знаний. Ward сочетает общие знания о здоровье с личным графом конкретного человека — какие продукты, активности и реакции глюкозы характерны именно для него. Ограничение: этот личный граф поначалу содержит очень мало информации — то есть для нового пользователя советы сначала будут слабее, чем для того, кто пользуется системой уже месяцами.

**EN:**
Now, Memory. Ward stores previous meals, the glucose responses that followed them, and past coaching outcomes — so the system builds up a real history for this specific person. The limitation: older information may become irrelevant when the user's condition or behavior changes — for example, after a medication change or a shift in lifestyle.

And Knowledge Representation. Ward combines general health knowledge with a personal graph of this specific person's foods, activities, and glucose responses. The limitation: that personal graph initially contains very limited information — meaning a brand-new user gets weaker advice at first than someone who's used the system for months.
