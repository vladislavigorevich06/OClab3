import os
import mmap
import random
import time
import resource

#имя временного бинарного файла
FILE_NAME = "mmap_test.bin"

#размер файла 100 мегабайт
FILE_SIZE = 100 * 1024 * 1024

#количество страниц для обращения
PAGES_TO_TOUCH = 1000


def create_file():
    #создание бинарного файла и заполнение его случайными данными
    with open(FILE_NAME, "wb") as f:
        f.write(os.urandom(FILE_SIZE))


def measure_access(mm, pages, page_size):
    #сохранение статистики использования ресурсов до доступа
    usage_before = resource.getrusage(resource.RUSAGE_SELF)

    #начало замера времени
    start = time.perf_counter_ns()

    #переменная для предотвращения оптимизаций
    s = 0

    #последовательный доступ к страницам в случайном порядке
    for p in pages:
        s += mm[p * page_size]

    #окончание замера времени
    end = time.perf_counter_ns()

    #сохранение статистики использования ресурсов после доступа
    usage_after = resource.getrusage(resource.RUSAGE_SELF)

    #возврат времени и количества page fault
    return {
        "time_ns": end - start,
        "minor_faults": usage_after.ru_minflt - usage_before.ru_minflt,
        "major_faults": usage_after.ru_majflt - usage_before.ru_majflt
    }


def main():
    #создание нового файла при запуске программы
    print("создание файла 100 мб...")
    create_file()

    #получение размера страницы памяти системы
    page_size = os.sysconf("SC_PAGE_SIZE")

    #максимальное количество страниц в файле
    max_pages = FILE_SIZE // page_size

    #генерация случайного порядка страниц
    pages = [random.randint(0, max_pages - 1) for _ in range(PAGES_TO_TOUCH)]

    #открытие файла для отображения в память
    with open(FILE_NAME, "r+b") as f:
        #отображение файла в адресное пространство процесса
        mm = mmap.mmap(f.fileno(), FILE_SIZE, access=mmap.ACCESS_READ)

        #первый проход по страницам
        print("первый доступ к страницам...")
        first = measure_access(mm, pages, page_size)

        #второй проход по тем же страницам
        print("второй доступ к тем же страницам...")
        second = measure_access(mm, pages, page_size)

        #закрытие отображения памяти
        mm.close()

    #удаление файла после завершения работы программы
    os.remove(FILE_NAME)

    #вывод результатов измерений
    print("\n=== результаты ===")

    print("первый проход:")
    print(f"время: {first['time_ns']} нс")
    print(f"minor faults: {first['minor_faults']}")
    print(f"major faults: {first['major_faults']}")

    print("\nвторой проход:")
    print(f"время: {second['time_ns']} нс")
    print(f"minor faults: {second['minor_faults']}")
    print(f"major faults: {second['major_faults']}")


#точка входа в программу
if __name__ == "__main__":
    main()
