import hashlib
import random


# Задание 1. Пропускная способность записи
def task1():
    networks = {"Ethereum": 30, "Binance Smart Chain": 160, "Solana": 50000}

    for name, tps in networks.items():
        print(f"{name}: {tps * 3600:,} транзакций/час")

    leader = max(networks, key=networks.__getitem__)
    print(f"Лидер: {leader}")


# Задание 2. Соотношение операций чтения к записи
def task2():
    writes = 500
    min_reads = writes * 100
    max_reads = writes * 10000

    print(f"Записей в секунду: {writes}")
    print(f"Минимум чтений/с: {min_reads:,}")
    print(f"Максимум чтений/с: {max_reads:,}")


# Задание 3. Простейший блокчейн из блоков
class Block:
    def __init__(self, index, data, prev_hash):
        self.index = index
        self.data = data
        self.prev_hash = prev_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        value = str(self.index) + self.data + self.prev_hash
        return hashlib.sha256(value.encode()).hexdigest()


def task3():
    chain = []
    data_items = ["Genesis block", "Second block", "Third block"]

    for index, data in enumerate(data_items):
        previous_hash = "0" if index == 0 else chain[-1].hash
        chain.append(Block(index, data, previous_hash))

    for block in chain:
        print(f"Блок {block.index}: hash={block.hash} prev={block.prev_hash}")


# Задание 4. Хеширование SHA-256
def sha256_text(value):
    return hashlib.sha256(value.encode()).hexdigest()


def task4():
    print(f"SHA-256('blockchain') =")
    print(sha256_text("blockchain"))


# Задание 5. Proof-of-Work
def mine(data, difficulty):
    nonce = 0
    prefix = "0" * difficulty

    while True:
        current_hash = sha256_text(data + str(nonce))
        if current_hash.startswith(prefix):
            return nonce, current_hash
        nonce += 1


def task5():
    nonce, result_hash = mine("block1", 4)
    print(f"difficulty=4, nonce={nonce}")
    print(f"hash={result_hash}")


# Задание 6. Корень дерева Меркла
def merkle_root(transactions):
    level = [sha256_text(tx) for tx in transactions]

    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])

        next_level = []
        for i in range(0, len(level), 2):
            next_level.append(sha256_text(level[i] + level[i + 1]))
        level = next_level

    return level[0]


def task6():
    transactions = ["transaction 1", "transaction 2", "transaction 3", "transaction 4"]
    print("Транзакции:", transactions)
    print("Merkle root:", merkle_root(transactions))


# Задание 7. Вероятность атаки 51%
def is_attack_threat(power_share):
    return power_share > 0.5


def task7():
    for share in [0.3, 0.51, 0.49, 0.6]:
        status = "УГРОЗА (атака 51%)" if is_attack_threat(share) else "безопасно"
        print(f"Доля мощности {share:.0%}: {status}")


# Задание 8. Tangle (DAG)
def task8():
    random.seed(42)
    transactions = []

    for i in range(6):
        if i < 2:
            transactions.append([])
            print(f"Транзакция {i} подтверждает: — (начальная)")
        else:
            approvals = random.sample(range(i), 2)
            transactions.append(approvals)
            print(f"Транзакция {i} подтверждает: {approvals}")


# Задание 9. Время подтверждения в IOTA
def confirmation_time(k, n):
    return k / n


def task9():
    k = 1000
    for n in [10, 100, 1000]:
        print(
            f"n={n:4} транзакций -> время подтверждения = "
            f"{confirmation_time(k, n):.2f} усл.ед."
        )


# Задание 10. Индексатор: транзакции и баланс адреса
def address_transactions(transactions, address):
    selected = [
        tx for tx in transactions if tx["from"] == address or tx["to"] == address
    ]

    balance = sum(tx["amount"] for tx in transactions if tx["to"] == address)
    balance -= sum(tx["amount"] for tx in transactions if tx["from"] == address)

    return selected, balance


def task10():
    transactions = [
        {"from": "Alice", "to": "Bob", "amount": 50},
        {"from": "Bob", "to": "Alice", "amount": 20},
        {"from": "Alice", "to": "Carol", "amount": 10},
    ]

    selected, balance = address_transactions(transactions, "Alice")
    print(f"Транзакции Alice ({len(selected)}):")
    for tx in selected:
        print(f"  {tx['from']} -> {tx['to']}: {tx['amount']}")
    print(f"Баланс Alice: {balance}")


# Задание 11. Статистика запросов по сабграфам
def subgraph_statistics(log):
    totals = {}
    for subgraph, count in log:
        totals[subgraph] = totals.get(subgraph, 0) + count

    busiest = max(totals, key=totals.__getitem__)
    total_requests = sum(totals.values())
    return totals, busiest, total_requests


def task11():
    log = [
        ("uniswap", 5000),
        ("aave", 3000),
        ("compound", 1500),
        ("uniswap", 7500),
        ("aave", 5500),
        ("compound", 3000),
    ]

    totals, busiest, total_requests = subgraph_statistics(log)
    for name, count in totals.items():
        print(f"{name}: {count:,} запросов")
    print(f"Самый нагруженный: {busiest}")
    print(f"Всего запросов: {total_requests:,}")


# Задание 12. Упрощённая цифровая подпись
def sign(message, private_key):
    return sha256_text(message + private_key)


def verify(message, signature, private_key):
    return sign(message, private_key) == signature


def task12():
    message = "Перевод 10 монет Alice -> Bob"
    private_key = "my_secret_key"
    signature = sign(message, private_key)

    print(f"Подпись: {signature}")
    print("Проверка верной подписи:", verify(message, signature, private_key))
    print(
        "Проверка при подмене сообщения:",
        verify("Перевод 100 монет Alice -> Bob", signature, private_key),
    )


# Задание 13. Кубиты: число состояний
def quantum_states(n):
    return 2**n


def task13():
    for n in [1, 2, 8, 127]:
        print(
            f"{n:3} кубит(ов): {quantum_states(n):,} состояний одновременно "
            f"| классика: {n} состояний"
        )


# Задание 14. Классическая факторизация
def factorize(number):
    factors = []
    divisor = 2

    while divisor * divisor <= number:
        while number % divisor == 0:
            factors.append(divisor)
            number //= divisor
        divisor += 1

    if number > 1:
        factors.append(number)

    return factors


def task14():
    for number in [15, 21, 91]:
        print(f"{number} = {' x '.join(map(str, factorize(number)))}")


# Задание 15. Дорожная карта кубитов
def task15():
    generations = [127, 433, 1121]
    growth_rates = [
        generations[i + 1] / generations[i] for i in range(len(generations) - 1)
    ]
    average_growth = sum(growth_rates) / len(growth_rates)
    forecast = round(generations[-1] * average_growth)

    print("Поколения кубитов:", generations)
    print("Коэффициенты роста:", [round(rate, 2) for rate in growth_rates])
    print(f"Средний темп роста: x{average_growth:.2f}")
    print(f"Прогноз следующего поколения: ~{forecast} кубитов")


if __name__ == "__main__":
    tasks = [
        task1,
        task2,
        task3,
        task4,
        task5,
        task6,
        task7,
        task8,
        task9,
        task10,
        task11,
        task12,
        task13,
        task14,
        task15,
    ]

    for number, task in enumerate(tasks, start=1):
        print(f"\\n{'=' * 15} ЗАДАНИЕ {number} {'=' * 15}")
        task()
