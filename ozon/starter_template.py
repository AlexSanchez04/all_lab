# -*- coding: utf-8 -*-
"""
Практикум «ТехноМаркет» — стартовый шаблон.
Заполняйте разделы своим кодом. Пути уже настроены на папку data/.
Запуск:  python starter_template.py     (или по ячейкам в Jupyter)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

DATA = "data"  # папка с исходными файлами

# ======================================================================
# Блок 1. Загрузка и первичный осмотр
# ======================================================================
# ВНИМАНИЕ: orders.csv — разделитель ';', десятичная запятая, кодировка utf-8-sig
orders = pd.read_csv(f"{DATA}/orders.csv", sep=";", decimal=",", encoding="utf-8-sig")
customers = pd.read_csv(f"{DATA}/customers.csv", encoding="utf-8-sig")
returns = pd.read_csv(f"{DATA}/returns.csv", encoding="utf-8-sig")
products = pd.read_excel(f"{DATA}/products.xlsx", sheet_name="Товары")

print(
    "orders:",
    orders.shape,
    "| customers:",
    customers.shape,
    "| returns:",
    returns.shape,
    "| products:",
    products.shape,
)
for name, df in [
    ("orders", orders),
    ("customers", customers),
    ("returns", returns),
    ("products", products),
]:
    print(f"\n----- {name} -----")
    print("shape:", df.shape)
    print(df.head())
    print("\ntypes:")
    print(df.dtypes)


# ======================================================================
# Блок 2. Очистка данных
# ======================================================================
orders["Дата"] = pd.to_datetime(
    orders["Дата"], format="mixed", dayfirst=True, errors="coerce"
)
print("\n2.1 Дата заказов -> datetime")
print(orders["Дата"].dtype)
print("Не распознано (NaT):", orders["Дата"].isna().sum())

# ----------------------------------------------------------------------
# TODO 2.2: полные дубликаты в orders и customers
# ----------------------------------------------------------------------
before_orders = len(orders)
orders = orders.drop_duplicates()
removed_orders = before_orders - len(orders)

before_customers = len(customers)
customers = customers.drop_duplicates()
removed_customers = before_customers - len(customers)

print("\n2.2 Дубликаты")
print(f"orders:    удалено {removed_orders} строк, осталось {len(orders)}")
print(f"customers: удалено {removed_customers} строк, осталось {len(customers)}")

# ----------------------------------------------------------------------
# TODO 2.3: убрать строки с Количество <= 0
# ----------------------------------------------------------------------
before_qty = len(orders)
orders = orders[orders["Количество"] > 0]
removed_qty = before_qty - len(orders)
print("\n2.3 Ошибочные количества (<= 0)")
print(f"удалено {removed_qty} строк, осталось {len(orders)}")

# ----------------------------------------------------------------------
# TODO 2.4: пропуски Скидка_процент -> 0; Пол -> "Не указан"
# ----------------------------------------------------------------------
orders["Скидка_процент"] = orders["Скидка_процент"].fillna(0)
customers["Пол"] = customers["Пол"].fillna("Не указан")

print("\n2.4 Пропуски заполнены")
print("orders['Скидка_процент'] NaN:", orders["Скидка_процент"].isna().sum())
print("customers['Пол'] NaN:", customers["Пол"].isna().sum())

# ----------------------------------------------------------------------
# TODO 2.5: нормализовать Город
# ----------------------------------------------------------------------
customers["Город"] = customers["Город"].str.strip().str.title()

print("\n2.5 Город нормализован")
print("Уникальных городов:", customers["Город"].nunique())
print(customers["Город"].value_counts().head())

# ----------------------------------------------------------------------
# TODO 2.6: Бренд -> strip(); Себестоимость -> медиана по категории
# ----------------------------------------------------------------------
products["Бренд"] = products["Бренд"].str.strip()

products["Себестоимость"] = products.groupby("Категория")["Себестоимость"].transform(
    lambda s: s.fillna(s.median())
)

print("\n2.6 products очищен")
print("Бренд -> strip(): готово")
print("Себестоимость NaN после заполнения:", products["Себестоимость"].isna().sum())


# ======================================================================
# Блок 3. Расчёты
# ======================================================================
orders["Выручка"] = (
    orders["Количество"] * orders["Цена"] * (1 - orders["Скидка_процент"] / 100)
)

print("\n3.1 Выручка посчитана")
print("Суммарная выручка:", round(orders["Выручка"].sum(), 2))
print(orders[["order_id", "Количество", "Цена", "Скидка_процент", "Выручка"]].head())

# ----------------------------------------------------------------------
# TODO 3.2: Прибыль = Выручка - Себестоимость_позиции
# ----------------------------------------------------------------------
orders = orders.merge(
    products[["product_id", "Себестоимость"]],
    on="product_id",
    how="left",
)
orders["Себестоимость_позиции"] = orders["Себестоимость"] * orders["Количество"]
orders["Прибыль"] = orders["Выручка"] - orders["Себестоимость_позиции"]

print("\n3.2 Прибыль посчитана")
print("Суммарная прибыль:", round(orders["Прибыль"].sum(), 2))
print(orders[["order_id", "Выручка", "Себестоимость_позиции", "Прибыль"]].head())

# ----------------------------------------------------------------------
# TODO 3.3: Год и Месяц из даты
# ----------------------------------------------------------------------
orders["Год"] = orders["Дата"].dt.year
orders["Месяц"] = orders["Дата"].dt.to_period("M")

print("\n3.3 Год и Месяц добавлены")
print(orders[["Дата", "Год", "Месяц"]].head())

# ----------------------------------------------------------------------
# TODO 3.4: онлайн-заказы со скидкой -> топ-10 по выручке
# ----------------------------------------------------------------------
online_disc = orders[(orders["Канал"] == "Онлайн") & (orders["Скидка_процент"] > 0)]
top10_online_disc = online_disc.sort_values("Выручка", ascending=False).head(10)

print("\n3.4 Топ-10 онлайн-заказов со скидкой по выручке")
print(
    top10_online_disc[
        [
            "order_id",
            "Дата",
            "product_id",
            "Количество",
            "Цена",
            "Скидка_процент",
            "Выручка",
        ]
    ].to_string(index=False)
)

# ======================================================================
# Блок 4. Группировки и агрегация
# ======================================================================
# Для аналитики по категориям добавим категорию товара к заказам
orders_products = orders.merge(
    products[["product_id", "Наименование", "Категория"]],
    on="product_id",
    how="left",
)

# ----------------------------------------------------------------------
# TODO 4.1: выручка по категориям
# ----------------------------------------------------------------------
revenue_by_category = (
    orders_products.groupby("Категория", as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
)

print("\n4.1 Выручка по категориям")
print(revenue_by_category.to_string(index=False))

# ----------------------------------------------------------------------
# TODO 4.2: выручка по каналам
# ----------------------------------------------------------------------
revenue_by_channel = (
    orders.groupby("Канал", as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
)

print("\n4.2 Выручка по каналам")
print(revenue_by_channel.to_string(index=False))

# ----------------------------------------------------------------------
# TODO 4.3: средний чек
# ----------------------------------------------------------------------
order_totals = orders.groupby("order_id", as_index=False)["Выручка"].sum()
avg_check = order_totals["Выручка"].mean()

print("\n4.3 Средний чек")
print("Заказов:", len(order_totals))
print("Средний чек:", round(avg_check, 2))

avg_check_by_channel = (
    orders.groupby(["Канал", "order_id"], as_index=False)["Выручка"]
    .sum()
    .groupby("Канал", as_index=False)["Выручка"]
    .mean()
    .rename(columns={"Выручка": "Средний_чек"})
)
print(avg_check_by_channel.to_string(index=False))

# ----------------------------------------------------------------------
# TODO 4.4: agg нескольких метрик по категориям
# ----------------------------------------------------------------------
agg_by_category = (
    orders_products.groupby("Категория")
    .agg(
        Выручка=("Выручка", "sum"),
        Прибыль=("Прибыль", "sum"),
        Количество=("Количество", "sum"),
        Заказов=("order_id", "nunique"),
        Средняя_скидка=("Скидка_процент", "mean"),
    )
    .sort_values("Выручка", ascending=False)
)

print("\n4.4 Метрики по категориям")
print(agg_by_category.round(2).to_string())


# ======================================================================
# Блок 5. Объединение таблиц (merge)
# ======================================================================
# ----------------------------------------------------------------------
# TODO 5.1: широкая таблица (заказы + клиенты + товары)
# ----------------------------------------------------------------------
wide = orders.merge(customers, on="customer_id", how="left")
wide = wide.merge(
    products[["product_id", "Наименование", "Категория", "Бренд"]],
    on="product_id",
    how="left",
)

print("\n5.1 Широкая таблица")
print("shape:", wide.shape)
print(
    wide[
        [
            "order_id",
            "Дата",
            "ФИО",
            "Город",
            "Сегмент",
            "Наименование",
            "Категория",
            "Выручка",
            "Прибыль",
        ]
    ].head()
)

# ----------------------------------------------------------------------
# TODO 5.2: топ-5 городов по выручке
# ----------------------------------------------------------------------
top_cities = (
    wide.groupby("Город", as_index=False)
    .agg(Выручка=("Выручка", "sum"), Заказов=("order_id", "nunique"))
    .sort_values("Выручка", ascending=False)
    .head(5)
)

print("\n5.2 Топ-5 городов по выручке")
print(top_cities.to_string(index=False))

# ----------------------------------------------------------------------
# TODO 5.3: показатели по сегментам клиентов
# ----------------------------------------------------------------------
by_segment = (
    wide.groupby("Сегмент")
    .agg(
        Выручка=("Выручка", "sum"),
        Прибыль=("Прибыль", "sum"),
        Заказов=("order_id", "nunique"),
        Клиентов=("customer_id", "nunique"),
    )
    .sort_values("Выручка", ascending=False)
)

print("\n5.3 Показатели по сегментам")
print(by_segment.round(2).to_string())


# ======================================================================
# Блок 6. Сводные таблицы и возвраты
# ======================================================================
# ----------------------------------------------------------------------
# TODO 6.1: pivot_table Категория x Канал
# ----------------------------------------------------------------------
pivot_cat_channel = pd.pivot_table(
    orders_products,
    values="Выручка",
    index="Категория",
    columns="Канал",
    aggfunc="sum",
    fill_value=0,
    margins=True,
    margins_name="Итого",
)

print("\n6.1 Выручка: Категория x Канал")
print(pivot_cat_channel.round(2).to_string())

# ----------------------------------------------------------------------
# TODO 6.2: возвраты по категориям и причинам
# ----------------------------------------------------------------------
returns_full = returns.merge(
    orders[["order_id", "product_id"]],
    on="order_id",
    how="left",
).merge(
    products[["product_id", "Наименование", "Категория"]],
    on="product_id",
    how="left",
)

returns_by_category = (
    returns_full.groupby("Категория", as_index=False)
    .agg(
        Возвратов=("return_id", "count"),
        Возвращено_единиц=("Количество_возврата", "sum"),
    )
    .sort_values("Возвращено_единиц", ascending=False)
)

returns_by_reason = (
    returns_full.groupby("Причина", as_index=False)
    .agg(
        Возвратов=("return_id", "count"),
        Возвращено_единиц=("Количество_возврата", "sum"),
    )
    .sort_values("Возвратов", ascending=False)
)

print("\n6.2 Возвраты по категориям")
print(returns_by_category.to_string(index=False))
print("\nВозвраты по причинам")
print(returns_by_reason.to_string(index=False))

# ----------------------------------------------------------------------
# TODO 6.3: доля возвратов по категориям
# ----------------------------------------------------------------------
sold_by_category = (
    orders_products.groupby("Категория", as_index=False)["Количество"]
    .sum()
    .rename(columns={"Количество": "Продано_единиц"})
)
returned_by_category = (
    returns_full.groupby("Категория", as_index=False)["Количество_возврата"]
    .sum()
    .rename(columns={"Количество_возврата": "Возвращено_единиц"})
)

return_share = sold_by_category.merge(
    returned_by_category, on="Категория", how="left"
).fillna({"Возвращено_единиц": 0})
return_share["Доля_возвратов_%"] = (
    return_share["Возвращено_единиц"] / return_share["Продано_единиц"] * 100
).round(2)
return_share = return_share.sort_values("Доля_возвратов_%", ascending=False)

print("\n6.3 Доля возвратов по категориям")
print(return_share.to_string(index=False))

# ----------------------------------------------------------------------
# TODO 6.4: топ-5 возвращаемых товаров
# ----------------------------------------------------------------------
top_returned = (
    returns_full.groupby(["product_id", "Наименование"], as_index=False)
    .agg(
        Возвратов=("return_id", "count"),
        Возвращено_единиц=("Количество_возврата", "sum"),
    )
    .sort_values("Возвращено_единиц", ascending=False)
    .head(5)
)

print("\n6.4 Топ-5 возвращаемых товаров")
print(top_returned.to_string(index=False))


# ======================================================================
# Блок 7. Временные ряды
# ======================================================================
# ----------------------------------------------------------------------
# TODO 7.1: выручка по месяцам (resample "ME")
# ----------------------------------------------------------------------
monthly_revenue = (
    orders.set_index("Дата")["Выручка"].resample("ME").sum().to_frame("Выручка")
)

print("\n7.1 Выручка по месяцам")
print(monthly_revenue.round(2).to_string())

# ----------------------------------------------------------------------
# TODO 7.2: лучший/худший месяц
# ----------------------------------------------------------------------
best_month = monthly_revenue["Выручка"].idxmax()
worst_month = monthly_revenue["Выручка"].idxmin()

print("\n7.2 Лучший и худший месяцы")
print(
    f"Лучший:        {best_month:%Y-%m} — {monthly_revenue.loc[best_month, 'Выручка']:.2f}"
)
print(
    f"Худший:        {worst_month:%Y-%m} — {monthly_revenue.loc[worst_month, 'Выручка']:.2f}"
)

# ----------------------------------------------------------------------
# TODO 7.3: скользящее среднее за 3 месяца
# ----------------------------------------------------------------------
monthly_revenue["Скользящее_среднее_3м"] = (
    monthly_revenue["Выручка"].rolling(window=3).mean()
)

print("\n7.3 Скользящее среднее за 3 месяца")
print(monthly_revenue.round(2).to_string())


# ======================================================================
# Блок 8. Визуализация (matplotlib) — сохраняйте в PNG
# ======================================================================
# ----------------------------------------------------------------------
# TODO 8.1: bar по категориям
# ----------------------------------------------------------------------
plt.figure(figsize=(10, 5))
plt.bar(
    revenue_by_category["Категория"], revenue_by_category["Выручка"], color="#4C72B0"
)
plt.title("Выручка по категориям")
plt.xlabel("Категория")
plt.ylabel("Выручка, руб.")
plt.xticks(rotation=45, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("vyruchka_po_kategoriyam.png", dpi=150, bbox_inches="tight")
plt.close()
print("\n8.1 Сохранено: vyruchka_po_kategoriyam.png")

# ----------------------------------------------------------------------
# TODO 8.2: line по месяцам
# ----------------------------------------------------------------------
plt.figure(figsize=(10, 5))
plt.plot(
    monthly_revenue.index,
    monthly_revenue["Выручка"],
    marker="o",
    color="#DD8452",
    label="Выручка",
)
plt.plot(
    monthly_revenue.index,
    monthly_revenue["Скользящее_среднее_3м"],
    linestyle="--",
    color="#55A868",
    label="Скользящее среднее 3 мес.",
)
plt.title("Выручка по месяцам")
plt.xlabel("Месяц")
plt.ylabel("Выручка, руб.")
plt.xticks(rotation=45, ha="right")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("vyruchka_po_mesyacam.png", dpi=150, bbox_inches="tight")
plt.close()
print("8.2 Сохранено: vyruchka_po_mesyacam.png")

# ----------------------------------------------------------------------
# TODO 8.3: pie каналы
# ----------------------------------------------------------------------
plt.figure(figsize=(7, 7))
plt.pie(
    revenue_by_channel["Выручка"],
    labels=revenue_by_channel["Канал"],
    autopct="%1.1f%%",
    startangle=90,
    colors=["#4C72B0", "#DD8452"],
)
plt.title("Доля каналов в выручке")
plt.tight_layout()
plt.savefig("doli_kanalov.png", dpi=150, bbox_inches="tight")
plt.close()
print("8.3 Сохранено: doli_kanalov.png")

# ----------------------------------------------------------------------
# TODO 8.4: barh топ-10 товаров
# ----------------------------------------------------------------------
top10_products = (
    orders_products.groupby(["product_id", "Наименование"], as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
    .head(10)
    .iloc[::-1]
)

plt.figure(figsize=(10, 6))
plt.barh(top10_products["Наименование"], top10_products["Выручка"], color="#55A868")
plt.title("Топ-10 товаров по выручке")
plt.xlabel("Выручка, руб.")
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("top10_tovarov.png", dpi=150, bbox_inches="tight")
plt.close()
print("8.4 Сохранено: top10_tovarov.png")


# ======================================================================
# Блок 9. Выгрузка отчёта в Excel (несколько листов + оформление)
# ======================================================================
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from numbers import Number

monthly_export = monthly_revenue.reset_index()
monthly_export["Дата"] = monthly_export["Дата"].dt.strftime("%Y-%m")

with pd.ExcelWriter("otchet.xlsx", engine="openpyxl") as writer:
    revenue_by_category.to_excel(
        writer, sheet_name="Выручка по категориям", index=False
    )
    revenue_by_channel.to_excel(writer, sheet_name="Выручка по каналам", index=False)
    agg_by_category.to_excel(writer, sheet_name="Метрики по категориям")
    top_cities.to_excel(writer, sheet_name="Топ-5 городов", index=False)
    by_segment.to_excel(writer, sheet_name="По сегментам")
    pivot_cat_channel.to_excel(writer, sheet_name="Категория x Канал")
    returns_by_category.to_excel(
        writer, sheet_name="Возвраты по категориям", index=False
    )
    returns_by_reason.to_excel(writer, sheet_name="Возвраты по причинам", index=False)
    return_share.to_excel(writer, sheet_name="Доля возвратов", index=False)
    top_returned.to_excel(writer, sheet_name="Топ возвращаемых", index=False)
    monthly_export.to_excel(writer, sheet_name="Выручка по месяцам", index=False)
    top10_products.to_excel(writer, sheet_name="Топ-10 товаров", index=False)

    # Оформление: шапка, ширины колонок, числовые форматы
    wb = writer.book
    header_fill = PatternFill("solid", fgColor="1F4E78")

    for ws in wb.worksheets:
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = header_fill
            cell.alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )

        ws.freeze_panes = "A2"

        for column_cells in ws.columns:
            max_len = max(
                len(str(cell.value)) if cell.value is not None else 0
                for cell in column_cells
            )
            ws.column_dimensions[get_column_letter(column_cells[0].column)].width = min(
                max(max_len + 2, 12), 50
            )

        for row in ws.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, Number):
                    cell.number_format = (
                        "#,##0.00" if isinstance(cell.value, float) else "#,##0"
                    )

print("\n9. Отчёт сохранён: otchet.xlsx")


# ======================================================================
# Блок 10 (повышенная сложность): ABC-анализ, RFM, когорты
# ======================================================================
# ----------------------------------------------------------------------
# TODO 10.1: ABC-анализ товаров по выручке
# ----------------------------------------------------------------------
abc = (
    orders_products.groupby(["product_id", "Наименование"], as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
)
abc["Доля_%"] = abc["Выручка"] / abc["Выручка"].sum() * 100
abc["Накопительная_доля_%"] = abc["Доля_%"].cumsum()
abc["ABC"] = np.where(
    abc["Накопительная_доля_%"] <= 80,
    "A",
    np.where(abc["Накопительная_доля_%"] <= 95, "B", "C"),
)

print("\n10.1 ABC-анализ товаров")
print(abc["ABC"].value_counts().sort_index().to_string())
print(abc.head(10).round(2).to_string(index=False))

# ----------------------------------------------------------------------
# TODO 10.2: RFM-анализ клиентов
# ----------------------------------------------------------------------
snapshot = orders["Дата"].max() + pd.Timedelta(days=1)
rfm = (
    orders.dropna(subset=["customer_id"])
    .groupby("customer_id")
    .agg(
        Recency=("Дата", lambda s: (snapshot - s.max()).days),
        Frequency=("order_id", "nunique"),
        Monetary=("Выручка", "sum"),
    )
)
rfm["R"] = pd.qcut(rfm["Recency"].rank(method="first"), 3, labels=[3, 2, 1]).astype(int)
rfm["F"] = pd.qcut(rfm["Frequency"].rank(method="first"), 3, labels=[1, 2, 3]).astype(
    int
)
rfm["M"] = pd.qcut(rfm["Monetary"].rank(method="first"), 3, labels=[1, 2, 3]).astype(
    int
)
rfm["RFM_сегмент"] = rfm["R"].astype(str) + rfm["F"].astype(str) + rfm["M"].astype(str)

print("\n10.2 RFM-анализ клиентов")
print("Клиентов:", len(rfm))
print(rfm["RFM_сегмент"].value_counts().head(10).to_string())
print(rfm.sort_values("Monetary", ascending=False).head(10).round(2).to_string())

# ----------------------------------------------------------------------
# TODO 10.3: когортный анализ по месяцу первой покупки
# ----------------------------------------------------------------------
first_purchase = (
    orders.dropna(subset=["customer_id"])
    .groupby("customer_id")["Дата"]
    .min()
    .dt.to_period("M")
)

orders_cohort = orders.copy()
orders_cohort["Когорта"] = orders_cohort["customer_id"].map(first_purchase)
orders_cohort["Месяц_заказа"] = orders_cohort["Дата"].dt.to_period("M")
period_diff = orders_cohort["Месяц_заказа"] - orders_cohort["Когорта"]
orders_cohort["Период"] = period_diff.apply(lambda x: x.n if pd.notna(x) else np.nan)

cohort = (
    orders_cohort.dropna(subset=["Период"])
    .groupby(["Когорта", "Период"])["customer_id"]
    .nunique()
    .unstack(fill_value=0)
)
cohort_retention = (cohort.div(cohort.iloc[:, 0], axis=0) * 100).round(1)

print("\n10.3 Когортный анализ: удержание клиентов, %")
print("Когорт:", len(cohort_retention))
print(cohort_retention.iloc[:6, :6].to_string())
