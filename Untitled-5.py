# %%
import socket
import json
import threading
from abc import ABC, abstractmethod

class AbstractDetector(ABC):
    """Абстрактний базовий клас для детекції аномалій"""
    @abstractmethod
    def analyze(self, amount: float) -> float:
        pass

class StandardDetector(AbstractDetector):
    """Детектор 1: Перевірка відносного розміру транзакції (Поліморфізм)"""
    def analyze(self, amount: float) -> float:
        limit = 10000
        return (amount / limit) if amount < limit else 0.1

class PatternDetector(AbstractDetector):
    """Детектор 2: Статистична аномалія (Поліморфізм)"""
    def analyze(self, amount: float) -> float:
        return 0.07 if amount > 5000 else 0.02

class AIAnomalyEngine:
    """Клас для ізоляції ризиків та виклику віртуальних методів"""
    def __init__(self, detectors: list):
        self.detectors = detectors 

    def validate_transaction(self, tx_data: dict):
        amount = tx_data.get("amount", 0)
        print(f"\n[ENGINE] Аналіз транзакції на суму: {amount}")
        
        for detector in self.detectors:
            risk = detector.analyze(amount)
            
            try:
                if risk > 0.06:
                    raise ValueError(f"КРИТИЧНИЙ РИЗИК: {risk:.4f} у детектора {type(detector).__name__}")
                print(f"[OK] {type(detector).__name__}: Ризик {risk:.4f} (в межах норми)")
            except ValueError as e:
                print(f"[ANOMALY DETECTED] {e}")
                return False, str(e)
        return True, "Approved"


class FinancialServer:
    def __init__(self, host='127.0.0.1', port=5555):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind((host, port))
        self.engine = AIAnomalyEngine([StandardDetector(), PatternDetector()])

    def start(self):
        self.server.listen(5)
        print(f"[*] Сервер моніторингу запущено на {self.server.getsockname()}")
        while True:
            client, addr = self.server.accept()
            threading.Thread(target=self.handle_client, args=(client,)).start()

    def handle_client(self, client_socket):
        try:
            data = client_socket.recv(1024).decode('utf-8')
            tx_data = json.loads(data)
            is_valid, message = self.engine.validate_transaction(tx_data)
            
            response = {"status": "SUCCESS" if is_valid else "BLOCKED", "reason": message}
            client_socket.send(json.dumps(response).encode('utf-8'))
        except Exception as e:
            print(f"[ERROR] Помилка мережі: {e}")
        finally:
            client_socket.close()

def run_client_mock(amount):
    """Функція-клієнт для імітації транзакції"""
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(('127.0.0.1', 5555))
        payload = json.dumps({"amount": amount})
        client.send(payload.encode('utf-8'))
        response = client.recv(1024).decode('utf-8')
        print(f"[CLIENT] Відповідь сервера: {response}")
        client.close()
    except ConnectionRefusedError:
        print("[CLIENT] Сервер недоступний!")


if __name__ == "__main__":
    srv = FinancialServer()
    threading.Thread(target=srv.start, daemon=True).start()

    import time
    time.sleep(1) 
    print("\n--- ТЕСТУВАННЯ ТРАНЗАКЦІЙ ---")
    run_client_mock(2500)  
    run_client_mock(8000)  
    run_client_mock(15000) 


