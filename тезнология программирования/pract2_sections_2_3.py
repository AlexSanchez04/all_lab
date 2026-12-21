from itertools import groupby
from random import Random, choices, randint
from string import ascii_letters


def calculate_sum(*, a, b):
    """2.2. Сложить два именованных аргумента."""
    return a + b


def select_word(i):
    """2.4. Выбрать слово с помощью среза из 19 символов."""
    return "mcwuoocdwhe"[i::3]


def demonstrate_section_2():
    """Продемонстрировать особенности языка."""
    print("2.1:", [0xF or "_" in "abc"])
    print("2.2:", calculate_sum(a=5, b=10))
    try:
        calculate_sum(5, 10)
    except TypeError as error:
        print("2.2:", error)

    a = 1
    b = 1
    c = int("300000")
    d = int("300000")
    print("2.3:", a is b, c is d)

    a, b = "py", "py"
    c = "".join(["p", "y"])
    print("2.3:", a is b, a == c, a is c)

    for i in range(3):
        print("2.4:", select_word(i))

    lst = ["a", "b", "c"]
    lst += "d"
    print("2.5:", lst)
    try:
        lst = lst + "d"
    except TypeError as error:
        print("2.5:", error)
    try:
        lst += 42
    except TypeError as error:
        print("2.5:", error)


def to_numbers_naive(s):
    """3.1. Преобразовать строки в целые числа циклом."""
    result = []
    for item in s:
        result.append(int(item))
    return result


def to_numbers(s):
    """3.1. Преобразовать строки в целые числа."""
    return [int(item) for item in s]


def count_unique_naive(s):
    """3.2. Посчитать различные элементы циклом."""
    unique = []
    for item in s:
        if item not in unique:
            unique.append(item)
    return len(unique)


def count_unique(s):
    """3.2. Посчитать различные хешируемые элементы."""
    return len(set(s))


def reverse_naive(s):
    """3.3. Обратить последовательность вручную."""
    result = s[:0]
    for i in range(len(s) - 1, -1, -1):
        result += s[i : i + 1]
    return result


def reverse(s):
    """3.3. Обратить последовательность срезом."""
    return s[::-1]


def find_indices_naive(s, x):
    """3.4. Найти индексы элемента циклом."""
    result = []
    for i in range(len(s)):
        if s[i] == x:
            result.append(i)
    return result


def find_indices(s, x):
    """3.4. Найти индексы элемента."""
    return [i for i, item in enumerate(s) if item == x]


def sum_even_indices_naive(s):
    """3.5. Сложить элементы с четными индексами циклом."""
    total = 0
    for i in range(0, len(s), 2):
        total += s[i]
    return total


def sum_even_indices(s):
    """3.5. Сложить элементы с четными индексами."""
    return sum(s[::2])


def longest_string_naive(s):
    """3.6. Найти самую длинную строку циклом."""
    longest = s[0]
    for item in s:
        if len(item) > len(longest):
            longest = item
    return longest


def longest_string(s):
    """3.6. Найти самую длинную строку непустого списка."""
    return max(s, key=len)


def is_harshad_naive(n):
    """3.7. Проверить положительное число Харшад циклом."""
    if n <= 0:
        return False
    digit_sum = 0
    number = n
    while number:
        digit_sum += number % 10
        number //= 10
    return n % digit_sum == 0


def is_harshad(n):
    """3.7. Проверить положительное число Харшад."""
    return n > 0 and n % sum(map(int, str(n))) == 0


def random_string_naive(max_size):
    """3.8. Создать случайную строку циклом."""
    result = ""
    for _ in range(randint(0, max_size)):
        result += choices(ascii_letters)[0]
    return result


def random_string(max_size):
    """3.8. Создать строку длиной от 0 до max_size включительно."""
    return "".join(choices(ascii_letters, k=randint(0, max_size)))


def rle_encode_naive(s):
    """3.9. Сжать последовательные повторы циклом."""
    result = []
    for char in s:
        if result and result[-1][0] == char:
            result[-1] = (char, result[-1][1] + 1)
        else:
            result.append((char, 1))
    return result


def rle_encode(s):
    """3.9. Сжать последовательные повторы."""
    return [(char, len(list(group))) for char, group in groupby(s)]


def demonstrate_section_3():
    """Показать результаты однострочных решений."""
    print("3.1:", to_numbers(["1", "2", "3"]))
    print("3.2:", count_unique([1, 2, 2, 3, 3]))
    print("3.3:", reverse([1, 2, 3, 4, 5]))
    print("3.4:", find_indices([1, 2, 3, 2, 4, 2], 2))
    print("3.5:", sum_even_indices([1, 2, 3, 4, 5]))
    print("3.6:", longest_string(["cat", "python", "dog"]))
    print("3.7:", is_harshad(18), is_harshad(19))
    print("3.8:", repr(random_string(10)))
    print("3.9:", rle_encode("ABBCCCDEF"))


def run_tests():
    """Сравнить решения на 100 случайных наборах данных."""
    rng = Random(42)
    assert calculate_sum(a=5, b=10) == 15
    assert [select_word(i) for i in range(3)] == ["much", "code", "wow"]
    assert len("'mcwuoocdwhe'[i::3]") == 19
    assert not is_harshad(0)
    assert not is_harshad(-18)
    assert rle_encode("") == []
    assert random_string(0) == ""
    for _ in range(100):
        s = [rng.randint(-10, 10) for _ in range(rng.randint(0, 30))]
        strings = [str(item) for item in s]
        x = rng.randint(-10, 10)
        n = rng.randint(1, 100_000)
        max_size = rng.randint(0, 30)
        words = [
            "".join(rng.choices("abc", k=rng.randint(0, 10)))
            for _ in range(rng.randint(1, 10))
        ]
        text = "".join(rng.choices("ABC", k=rng.randint(0, 50)))

        assert to_numbers(strings) == to_numbers_naive(strings)
        assert count_unique(s) == count_unique_naive(s)
        assert reverse(s) == reverse_naive(s)
        assert reverse(text) == reverse_naive(text)
        assert find_indices(s, x) == find_indices_naive(s, x)
        assert sum_even_indices(s) == sum_even_indices_naive(s)
        assert longest_string(words) == longest_string_naive(words)
        assert is_harshad(n) == is_harshad_naive(n)
        for generate in (random_string, random_string_naive):
            generated = generate(max_size)
            assert len(generated) <= max_size
            assert all(char in ascii_letters for char in generated)
        encoded = rle_encode(text)
        assert encoded == rle_encode_naive(text)
        assert "".join(char * count for char, count in encoded) == text
    print("Все тесты пройдены: 100 случайных наборов данных.")


def main():
    """Запустить оба раздела и тесты."""
    demonstrate_section_2()
    print()
    demonstrate_section_3()
    print()
    run_tests()


if __name__ == "__main__":
    main()
