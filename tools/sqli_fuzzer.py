import requests
import sys
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

# Вот она, наша функция!
def test_sqli(url):
    print(f"[*] Тестируем URL: {url}")
    
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)
    
    if not query_params:
        print("[-] В URL нет параметров для тестирования. Добавь что-то вроде ?id=1")
        return

    param_to_test = list(query_params.keys())[0]
    print(f"[*] Тестируем параметр: {param_to_test}")

    try:
        baseline_response = requests.get(url, timeout=5)
        baseline_len = len(baseline_response.text)  # ИСПРАВЛЕНО: везде baseline_len
        baseline_status = baseline_response.status_code
        print(f"[+] Базовый ответ: Статус {baseline_status}, Длина {baseline_len} байт.")
    except Exception as e:
        print(f"[-] Ошибка при выполнении базового запроса: {e}")
        return

    payload = query_params[param_to_test][0] + "'"
    query_params[param_to_test] = [payload]

    new_query = urlencode(query_params, doseq=True)
    tested_url = urlunparse((parsed_url.scheme, parsed_url.netloc, parsed_url.path, parsed_url.params, new_query, parsed_url.fragment))

    print(f"[*] Отправляем payload: {tested_url}")

    try:
        test_response = requests.get(tested_url, timeout=5)

        if test_response.status_code >= 500:
            print(f"[!!!] ВОЗМОЖНАЯ УЯЗВИМОСТЬ! Статус вернул код ошибки {test_response.status_code}")
        elif "SQL" in test_response.text or "syntax error" in test_response.text or "ORA-" in test_response.text:
            print(f"[!!!] ВОЗМОЖНАЯ УЯЗВИМОСТЬ! В ответе найдена SQL-ошибка.")
        elif len(test_response.text) != baseline_len:
            print(f"[?] Внимание: длина ответа изменилась (было {baseline_len}, стало {len(test_response.text)}).")
        else:
            print("[+] Ошибок не обнаружено (это не гарантирует безопасность, но явных признаков нет).")
    except Exception as e:
        print(f"[-] Ошибка при отправке payload: {e}")

# Запуск скрипта
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Использование: python sqli_fuzzer.py <URL>")
        print("Пример: python sqli_fuzzer.py 'https://0a2a00f6044f314783c6560300cf0072.web-security-academy.net/filter?category=Gifts'")
        sys.exit(1)
    
    # Передаем URL из командной строки в функцию
    test_sqli(sys.argv[1])
