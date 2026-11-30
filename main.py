
import random
import time
import sys

# ==========================================
#               LOOT HUNTER
# ==========================================

coins = 100
luck = 0
opened = 0
inventory = []

CHEST_COST = 25
MAX_LUCK = 200
LUCK_STEP = 20

# Базові шанси рідкості
BASE_CHANCES = {
    "Common": 60,
    "Uncommon": 25,
    "Rare": 10,
    "Epic": 4,
    "Legendary": 1,
}

# Множники удачі для кожної рідкості
LUCK_FACTORS = {
    "Common": 250,
    "Uncommon": 300,
    "Rare": 150,
    "Epic": 75,
    "Legendary": 40,
}

# ==========================================
#               LOOT TABLE
# ==========================================

loot_table = {
    "Common": [
        {"name": "Старий камінь", "price": 5},
        {"name": "Іржавий цвях", "price": 5},
        {"name": "Суха гілка", "price": 5},
        {"name": "Тріснута мушля", "price": 6},
        {"name": "Потьмяніла монета", "price": 7},
        {"name": "Порожня пляшка", "price": 7},
        {"name": "Обривок тканини", "price": 8},
        {"name": "Глиняний уламок", "price": 8},
        {"name": "Сірий гриб", "price": 9},
        {"name": "Стара кістка", "price": 9},
    ],

    "Uncommon": [
        {"name": "Срібний перстень", "price": 20},
        {"name": "Мідний амулет", "price": 18},
        {"name": "Шкіряний гаманець", "price": 19},
        {"name": "Зелений самоцвіт", "price": 22},
        {"name": "Старовинний компас", "price": 24},
        {"name": "Мисливський кинджал", "price": 25},
        {"name": "Бронзовий кубок", "price": 21},
        {"name": "Перо фенікса", "price": 27},
        {"name": "Бурштинова намистина", "price": 23},
        {"name": "Срібний ґудзик", "price": 20},
    ],

    "Rare": [
        {"name": "Кристал", "price": 75},
        {"name": "Сапфір", "price": 80},
        {"name": "Рунічний камінь", "price": 85},
        {"name": "Місячний уламок", "price": 90},
        {"name": "Зачарований лук", "price": 95},
        {"name": "Маска мандрівника", "price": 70},
        {"name": "Стародавній сувій", "price": 78},
        {"name": "Смарагдовий перстень", "price": 88},
        {"name": "Кинджал тіней", "price": 98},
        {"name": "Серце голема", "price": 100},
    ],

    "Epic": [
        {"name": "Магічний меч", "price": 250},
        {"name": "Посох блискавки", "price": 280},
        {"name": "Обладунок драконоборця", "price": 320},
        {"name": "Амулет безсмертя", "price": 300},
        {"name": "Книга заборонених заклять", "price": 275},
        {"name": "Лук зоряного мисливця", "price": 290},
        {"name": "Сокира титанів", "price": 350},
        {"name": "Плащ невидимості", "price": 330},
        {"name": "Кристал душі", "price": 260},
        {"name": "Королівський скіпетр", "price": 310},
    ],

    "Legendary": [
        {"name": "Корона дракона", "price": 1000},
        {"name": "Меч вічного полум'я", "price": 1200},
        {"name": "Серце стародавнього дракона", "price": 1500},
        {"name": "Артефакт творця", "price": 2000},
        {"name": "Кільце всемогутності", "price": 1800},
        {"name": "Крила фенікса", "price": 1350},
        {"name": "Сфера нескінченності", "price": 1750},
        {"name": "Тризуб морського владики", "price": 1400},
        {"name": "Золоте руно богів", "price": 1600},
        {"name": "Кристал абсолютної сили", "price": 1900},
    ],
}

# ==========================================
#                COLORS
# ==========================================

COLORS_ENABLED = sys.stdout.isatty()

COLORS = {
    "Common": "\033[37m",
    "Uncommon": "\033[32m",
    "Rare": "\033[34m",
    "Epic": "\033[35m",
    "Legendary": "\033[33m",
}

RESET = "\033[0m"


def color_text(text, rarity=None):
    if not COLORS_ENABLED:
        return str(text)

    color = COLORS.get(rarity, "")
    return f"{color}{text}{RESET}"


# ==========================================
#                UTILITIES
# ==========================================

def pause():
    try:
        input("\nНатисни Enter, щоб продовжити...")
    except (EOFError, KeyboardInterrupt):
        pass


def get_luck_multiplier(rarity):
    """Повертає множник удачі для конкретної рідкості."""
    factor = LUCK_FACTORS[rarity]

    if rarity == "Common":
        return max(0.15, 1 - luck / factor)

    return 1 + luck / factor


def get_current_chances():
    """Обчислює реальні шанси кожної рідкості у відсотках."""
    weights = {}

    for rarity, base_chance in BASE_CHANCES.items():
        multiplier = get_luck_multiplier(rarity)
        weights[rarity] = base_chance * multiplier

    total_weight = sum(weights.values())

    percentages = {
        rarity: (weight / total_weight) * 100
        for rarity, weight in weights.items()
    }

    return weights, percentages


# ==========================================
#                UI
# ==========================================

def title():
    print("\n" + "=" * 42)
    print("             🎲 LOOT HUNTER")
    print("=" * 42)


def show_stats():
    print(f"\n💰 Монети: {coins}")
    print(f"🍀 Удача: +{luck}%")
    print(f"📦 Відкрито скринь: {opened}")
    print(f"🎒 Предметів у сумці: {len(inventory)}")


# ==========================================
#              OPEN CHEST
# ==========================================

def open_chest():
    global coins, opened

    if coins < CHEST_COST:
        print("\n❌ Недостатньо монет!")
        return

    # Оплата скрині
    coins -= CHEST_COST
    opened += 1

    weights, _ = get_current_chances()

    print("\n🔓 Відкриваємо скриню...")
    time.sleep(0.5)
    print("...")
    time.sleep(0.5)

    # Визначаємо рідкість
    rarity = random.choices(
        list(weights.keys()),
        weights=list(weights.values()),
        k=1
    )[0]

    # Випадковий предмет відповідної рідкості
    item = random.choice(loot_table[rarity])

    # Створюємо копію предмета, додаючи рідкість
    obtained_item = {
        "name": item["name"],
        "price": item["price"],
        "rarity": rarity,
    }

    inventory.append(obtained_item)

    print("\n✨ ТИ ОТРИМАВ:")
    print(color_text(f"🎁 {item['name']}", rarity))
    print(f"🏷️ Рідкість: {color_text(rarity, rarity)}")
    print(f"💵 Вартість: {item['price']} монет")


# ==========================================
#              INVENTORY
# ==========================================

def show_inventory():
    if not inventory:
        print("\n🎒 Інвентар порожній.")
        return

    print("\n" + "=" * 42)
    print("                 🎒 ІНВЕНТАР")
    print("=" * 42)

    for i, item in enumerate(inventory, 1):
        rarity = item["rarity"]

        name = color_text(item["name"], rarity)
        rarity_text = color_text(rarity, rarity)

        print(
            f"{i:>3}. {name} | "
            f"{rarity_text} | "
            f"💰 {item['price']}"
        )

    total_value = sum(item["price"] for item in inventory)

    print("-" * 42)
    print(f"📦 Предметів: {len(inventory)}")
    print(f"💰 Загальна вартість: {total_value}")


# ==========================================
#              SELL ITEMS
# ==========================================

def sell_items():
    global coins

    if not inventory:
        print("\n🎒 Немає предметів для продажу.")
        return

    total = sum(item["price"] for item in inventory)
    count = len(inventory)

    print(f"\n🛒 Продано предметів: {count}")
    print(f"💰 Отримано: {total} монет")

    coins += total
    inventory.clear()

    print(f"💵 Тепер у тебе {coins} монет.")


# ==========================================
#              LUCK UPGRADE
# ==========================================

def upgrade_luck():
    global coins, luck

    if luck >= MAX_LUCK:
        print("\n✨ Удача вже максимальна!")
        return

    # Наступне покращення не може перевищити максимум
    upgrade_amount = min(LUCK_STEP, MAX_LUCK - luck)
    cost = 150 + luck * 2

    print("\n🍀 ПОКРАЩЕННЯ УДАЧІ")
    print("-" * 30)
    print(f"Поточна удача: {luck}%")
    print(f"Покращення: +{upgrade_amount}%")
    print(f"Нова удача: {luck + upgrade_amount}%")
    print(f"Ціна: {cost} монет")

    if coins < cost:
        print("\n❌ Недостатньо монет!")
        return

    answer = input("\nКупити покращення? (y/n): ").strip().lower()

    if answer in ("y", "yes", "т", "так"):
        coins -= cost
        luck += upgrade_amount

        print(f"\n✨ Удачу збільшено до {luck}%!")
    else:
        print("\nПокращення скасовано.")


# ==========================================
#              DROP CHANCES
# ==========================================

def show_odds():
    _, percentages = get_current_chances()

    print("\n" + "=" * 42)
    print("             📊 ШАНСИ ЛУТУ")
    print("=" * 42)

    for rarity, percentage in percentages.items():
        color = COLORS.get(rarity, "")

        bar_length = round(percentage / 2)
        bar = "█" * bar_length

        print(
            f"{color}{rarity:<10}{RESET} "
            f"{percentage:>6.2f}%  {bar}"
        )

    print("-" * 42)
    print(f"🍀 Твій бонус удачі: +{luck}%")
    print(f"🎁 Ціна скрині: {CHEST_COST} монет")
    print("=" * 42)


# ==========================================
#              MAIN MENU
# ==========================================

def main():
    global coins

    while True:
        title()
        show_stats()

        print("\n[1] 🔓 Відкрити скриню")
        print("[2] 🎒 Інвентар")
        print("[3] 🛒 Продати всі предмети")
        print("[4] 🍀 Покращити удачу")
        print("[5] 📊 Шанси луту")
        print("[0] 🚪 Вийти")

        try:
            choice = input("\nТвій вибір: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋 Гру завершено.")
            break

        if choice == "1":
            open_chest()

        elif choice == "2":
            show_inventory()

        elif choice == "3":
            sell_items()

        elif choice == "4":
            upgrade_luck()

        elif choice == "5":
            show_odds()

        elif choice == "0":
            print("\n👋 Дякую за гру в Loot Hunter!")
            print(f"📦 Відкрито скринь: {opened}")
            print(f"💰 Залишилося монет: {coins}")
            print(f"🍀 Удача: {luck}%")
            break

        else:
            print("\n❌ Невідомий пункт меню.")

        pause()


# ==========================================
#              START
# ==========================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Гру перервано.")
