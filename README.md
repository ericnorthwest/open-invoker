# Open Invoker

Forge-мод для Minecraft 1.20.1 — восстановление механик мода **Invoker** (автор оригинала — **heercett**, CurseForge: <https://www.curseforge.com/minecraft/mc-mods/invoker>).

Это **исходный код, восстановленный вручную**: декомпилированные классы оригинального мода были перенесены в чистый MDK-проект с официальными Mojang-маппингами (SRG → Mojang через `output.tsrg` ForgeGradle). Механика перенесена 1-в-1, без «улучшений».

## Что внутри

Мод добавляет:

- **3 сферы** (Quas / Wex / Exort) и систему их комбинаций — 10 заклинаний: Cold Snap, Ghost Walk, Ice Wall, EMP, Tornado, Alacrity, Sun Strike, Forge Spirit, Chaos Meteor, Deafening Blast
- **Предметы**: Scythe of Vyse, Refresher Orb, Essence
- **Эффект** Hex (проклятие)
- HUD с орбами и кулдаунами, настраиваемый экран мода, бинды клавиш
- Сущность-визуал `ArcaneVisual` с кастомным рендером (10+ видов анимаций)
- Звуки и текстуры из оригинального мода

## Сборка

Требования: JDK 17, доступ к интернету (ForgeGradle скачает зависимости).

```bash
./gradlew build
```

Готовый jar появится в `build/libs/openinvoker-0.1.0.jar`.

Установка: брось jar в папку `mods` Minecraft **1.20.1** + **Forge 47.x**.

## Управление

Клавиши настраиваются в Options → Controls → Open Invoker:

| Клавиша | Действие |
|---|---|
| Quas / Wex / Exort | Добавление сферы соответствующего типа |
| Invoke | Каст текущей комбинации |
| First / Second Cast | Каст первого/второго слота |

## Структура проекта

```
src/main/java/com/ericnorthwest/openinvoker/
├── Invoker.java          # мод-класс, регистрации (items/effects/entities)
├── InvokerLogic.java     # логика сфер, урона, баффов
├── SpellEngine.java      # каст и эффекты заклинаний
├── Spell.java            # enum заклинаний и их рецепты
├── Balance.java          # числовой баланс
├── Progression.java      # прогрессия/ранги
├── CombatRules.java      # боевые правила
├── InvokerItems.java     # предметы (scythe/refresher)
├── InvokerState.java     # состояние игрока (сферы, кулдауны)
├── InvokerNetwork.java   # сетевой синхронизации HUD
├── InvokerSounds.java    # регистрация звуков
├── ArcaneVisual.java     # сущность-визуал
├── HudLayout.java        # раскладка HUD
└── client/               # клиентские классы (рендер, HUD, экран, модель)
tools/
└── srg2mojang.py         # скрипт конвертации SRG → Mojang (использовался при переносе)
```

## Лицензия

[MIT](LICENSE) — см. файл LICENSE.

Оригинальный мод Invoker принадлежит его автору (**heercett**). Данный репозиторий — независимое восстановление исходного кода по декомпилированным классам для образовательных целей; все права на оригинальные ассеты (текстуры, звуки, модели) и идею mechanical design принадлежат их авторам.