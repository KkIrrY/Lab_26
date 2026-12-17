import os
import json
import requests

# Режим работы: REAL_LLM=1 включает реальный запрос к локальному серверу Ollama
REAL = os.getenv('REAL_LLM') == '1'
MODEL = os.getenv('OLLAMA_MODEL', 'qwen2.5:0.5b')

def ask(messages, temperature=0.2):
    """
    Отправляет запрос к LLM или возвращает имитацию ответа.
    messages — список словарей {'role': ..., 'content': ...}
    """
    payload = {
        'model': MODEL,
        'messages': messages,
        'stream': False,
        'options': {
            'temperature': temperature,
            'top_p': 0.9
        }
    }

    if not REAL:
        # Имитация: просто возвращаем текст вопроса с пометкой режима
        return {
            'message': {'content': '[ИМИТАЦИЯ] ' + messages[-1]['content']},
            'mode': 'mock'
        }

    try:
        response = requests.post(
            'http://127.0.0.1:11434/api/chat',
            json=payload,
            timeout=90
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f'Ошибка запроса к API: {e}')
        raise


#Шаг 2. Сохранение истории
history = [{'role': 'system', 'content': 'Отвечай кратко.'}]
questions = ['Как сохранить игру?', 'А как загрузить её?']

for q in questions:
    history.append({'role': 'user', 'content': q})
    try:
        data = ask(history)
        answer = data['message']['content']
        print(answer)
        history.append({'role': 'assistant', 'content': answer})
    except Exception:
        # Если произошла ошибка сети, убираем незавершенный вопрос из истории
        history.pop()
        print('Ошибка API, прервано.')
        break

with open('dialog.json', 'w', encoding='utf-8') as f:
    json.dump({
        'mode': 'real' if REAL else 'mock',
        'messages': history
    }, f, ensure_ascii=False, indent=2)
print(f'Сообщений сохранено: {len(history)}')

#Шаг 3. Проверка параметров генерации
question = [{'role': 'user', 'content': 'Назови два способа учить Python.'}]
for temp in [0.2, 0.8]:
    try:
        data = ask(question, temperature=temp)
        print(f'temperature={temp}: {data["message"]["content"]}')
    except Exception:
        print('Нет корректного ответа сервера')
        break