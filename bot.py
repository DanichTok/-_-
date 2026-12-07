import discord
from discord.ext import commands
from discord import app_commands
import datetime
import asyncio
import json
import os
import time
from collections import defaultdict
from datetime import timezone

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix='/', intents=intents, help_command=None)

# ==========================================
# НАСТРОЙКИ ID И КОНФИГУРАЦИЯ
# ==========================================
BOT_OWNER_ID = 686867043240509470
ADMIN_IDS = [686867043240509470, 1470749817083789431]
MOD_IDS = [1458890892063539261]

ROLE_HEAD_ID = 1316732515477618689
ROLE_DEPUTY_ID = 1456973663990714459
ROLE_FIRST_LOTHRICK_ID = 1354890125208977559
ROLE_LOTHRICK_ID = 1287500361804021871
ROLE_OATH_BEARER_ID = 1288535882487304293
ROLE_FAN_ID = 1409539851573006466

COMBAT_ROLES = {ROLE_HEAD_ID, ROLE_DEPUTY_ID, ROLE_FIRST_LOTHRICK_ID, ROLE_LOTHRICK_ID, ROLE_OATH_BEARER_ID}
LOG_CHANNEL_ID = 1512775927770386432

FORBIDDEN_WORDS = ["слово1", "слово2"]
SPAM_THRESHOLD = 5
SPAM_TIME_WINDOW = 10
WARN_LIMIT = 3
WARN_ACTION = "kick"

WARNS_FILE = "warns.json"

spam_tracker = defaultdict(list)

# ==========================================
# 📝 БАЗА ДАННЫХ ШАБЛОНОВ ЗАЯВОК
# ==========================================
APPLICATION_FORMS = [
    {
        "title": "📝 Заявка: Основной PvP сервер Lothric",
        "description": "Заполните эту анкету для вступления в наш основной боевой состав.",
        "fields": [
            {"name": "1. Никнейм", "value": "Ваш ник в Discord и Minecraft", "inline": True},
            {"name": "2. Сколько лет", "value": "Ваш реальный возраст", "inline": True},
            {"name": "3. Почему выбрали именно этот проект?", "value": "Честно говоря, я давно наблюдаю за вашим кланом со стороны и мне искренне нравится, как вы держитесь вместе во время варов и ивентов. Меня привлекает не просто сильная PvP-составляющая, а именно атмосфера взаимовыручки и четкая структура, где каждый знает свою роль. Я устал от случайных сборищ и ищу по-настоящему сплоченную команду, где ценят адекватность, желание развиваться и готовность прикрывать спину тиммейтов в любой ситуации.", "inline": False},
            {"name": "4. Ваш опыт на других проектах", "value": "Я играю в Minecraft уже много лет и прошел путь от обычного выживальщика до опытного PvP-бойца на различных модовых и ванильных серверах. Был участником нескольких кланов, где начинал с нуля, но благодаря старательности и желанию учиться быстро рос в звании. Хорошо чувствую тайминги, умею работать с зельями, эндер-перлами и строить грамотную позицию в замесе. К критике отношусь спокойно, всегда анализирую свои ошибки после поражений, чтобы в следующий раз сыграть лучше.", "inline": False},
            {"name": "5. Какие планы у вас на сервере?", "value": "Моя главная цель на старте — максимально быстро влиться в коллектив, доказать свою надежность на деле, а не на словах, и стать полноценной боевой единицей клана. Я планирую регулярно посещать тренировки и вары, чтобы моя помощь была ощутимой. В будущем мне бы хотелось заработать доверие руководства, возможно, помогать с набором и обучением новичков, а также участвовать в планировании тактик, чтобы вместе мы становились только сильнее и авторитетнее на сервере.", "inline": False},
            {"name": "6. Расскажите о себе, чем занимаетесь, что умеете?", "value": "В жизни я довольно спокойный и ответственный человек, что приучило меня к дисциплине и тайм-менеджменту. В игре я универсал: могу как часами добывать ресурсы и строить фермы для общей пользы, так и грамотно отыграть свою роль на спавне во время масштабного замеса. Я не токсик, не люблю бессмысленные конфликты в чате и всегда стараюсь поддерживать боевой дух команды, даже если ситуация на поле боя складывается не в нашу пользу.", "inline": False}
        ],
        "footer": "Lothric PvP • Дисциплина, Честь, Победа"
    },
    {
        "title": "📝 Заявка: Технический / Vanilla сервер Lothric",
        "description": "Анкета для вступления в техническое крыло клана (строители, фермеры, редстоунеры).",
        "fields": [
            {"name": "1. Никнейм", "value": "Ваш ник в Discord и Minecraft", "inline": True},
            {"name": "2. Сколько лет", "value": "Ваш реальный возраст", "inline": True},
            {"name": "3. Почему хотите именно к нам?", "value": "Мне очень импонирует ваш подход к развитию инфраструктуры. Я видел ваши автоматизированные фермы и базу, и понимаю, что вы цените качество и оптимизацию. Я ищу команду, где мой технический склад ума и умение строить эффективные механизмы будут действительно востребованы. Мне важно быть частью проекта, который растет не только за счет PvP, но и за счет мощной экономической и технической базы, которую я готов помогать укреплять каждый день.", "inline": False},
            {"name": "4. Ваш технический опыт и навыки", "value": "Я отлично разбираюсь в механиках Minecraft: от постройки компактных ферм ресурсов и сортировочных систем до создания сложных редстоун-схем. На прошлых проектах я отвечал за обеспечение клана материалами, постройку хранилищ и оптимизацию лаг-машин. Я умею работать внимательно, не порчу чужие постройки и всегда согласовываю крупные изменения в инфраструктуре с руководством, чтобы все работало как единый, слаженный механизм.", "inline": False},
            {"name": "5. Какие планы у вас на сервере?", "value": "В первую очередь я хочу оценить текущее состояние базы и предложить свои идеи по её улучшению или расширению. Планирую взять на себя ответственность за бесперебойное снабжение клана ресурсами (еда, броня, инструменты), чтобы бойцы могли фокусироваться на войнах, не отвлекаясь на быт. В долгосрочной перспективе хочу построить флагманский проект для клана, которым мы все будем гордиться и который станет нашей визитной карточкой на сервере.", "inline": False},
            {"name": "6. Расскажите о себе, чем занимаетесь, что умеете?", "value": "В реальной жизни я увлекаюсь программированием и инженерией, что напрямую помогает мне в игре при создании сложных механизмов. Я усидчивый, внимательный к деталям человек, который получает удовольствие от процесса созидания и оптимизации. В команде я ценю четкое распределение обязанностей и всегда готов прийти на помощь, если у кого-то возникли проблемы с постройкой или не хватает ресурсов для реализации общей идеи.", "inline": False}
        ],
        "footer": "Lothric Tech • Строим будущее клана"
    }
]

# ==========================================
# 🚫 ТЕКСТ ЗАПРЕЩЁННЫХ МОДОВ (разбит на 3 части)
# ==========================================
FORBIDDEN_MODS_PART1 = (
    "═══════════════════════════════════════════════════════════════\n"
    "🚫 ЗАПРЕЩЁННЫЕ МОДЫ И ЧИТЫ КЛАНА LOTHRIC\n"
    "═══════════════════════════════════════════════════════════════\n\n"
    "⚠️ Использование любого из перечисленных модов ведёт к БАНУ без предупреждения.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "1. ЧИТ-КЛИЕНТЫ И PvP-МОДЫ\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "Meteor, LiquidBounce, DoomsDay, Vec.dll, Vape, Drip, Augustus,\n"
    "Wexside, Delta client, Nursultan client, Astolfo client,\n"
    "Catlavan, Impact, ExLoader и любые аналоги.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "2. АВТО-ЗАМЕНА / УСТАНОВКА ПРЕДМЕТОВ И БЫСТРЫЙ ЛУТ\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "Duch Cart Fix / Duch Essential, AutoSwitch, QuickSlot,\n"
    "QuickSwap, TotemSwap, ChestStealer, ItemScroller,\n"
    "Mouse Tweaks, Inventory Profiles Next (с авто-сортировкой),\n"
    "LightweightInventorySorting, JSMacros, AutoHotkey,\n"
    "любые скрипты/макросы.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "3. АВТО-ПОСТАНОВКА РЕЛЬС / КАРТОВ, АВТО-СТРЕЛЬБА\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "MGI's Auto-Cart PvP, AutoCart, TNTCartAlert, CartCore Lite,\n"
    "Auto X-Bow Cart, Auto TNT Cart, Bow Boost / Bow Boostin и т.д.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "4. ПОДСВЕТКА СОЮЗНИКОВ / ЗАЩИТА ОТ УДАРОВ\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "TeamESP, FriendHighlighter, AntiFriendlyFire, NoTeamAttack,\n"
    "TeamRadar, BVFriends и любые аналоги.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "5. ВИДИМОСТЬ БАРЬЕРОВ И СКРЫТЫХ ОБЪЕКТОВ\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "VisibleBarriers, Legacy Visible Barrier, Visual Barriers,\n"
    "BarrierVisibilityMod, ICU, Adventure Map Developer, True Sight."
)

FORBIDDEN_MODS_PART2 = (
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "6. АННУЛИРОВАНИЕ ЭФФЕКТОВ\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "RemoveWardenEffect, DarknessBegone, ClearViews, NoBlindness,\n"
    "NoDarkness, NoLevitation, NoPoison, NoWither, NoSlowness,\n"
    "NoMiningFatigue, NoWeakness, NoNausea, NoHunger, NoSlowdown\n"
    "и любые аналоги.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "7. ПОИСК СТЕШЕЙ / БАЗ / СИДОВ / ИГРОКОВ / СУЩНОСТЕЙ\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "Xray(+rp), AdvancedXRay, DiamondScanner, CaveFinder,\n"
    "ObjectLocator, EntityLocator, BlockLocator, ChestLocator,\n"
    "SpawnerLocator, StrongholdLocator, PortalLocator,\n"
    "EndGatewayLocator, DungeonLocator, TempleLocator,\n"
    "VillageLocator, SeedCracker, SeedCrackerX, SeedMapper,\n"
    "Item Tracker, ChunkAnimator, FootprintParticle,\n"
    "Distant Horizons, Voxy, Farsight, ReplayMod / FlashBack\n"
    "(для поиска баз), Freecam, Perspective, Orthocamera,\n"
    "ESP, PlayerESP, MobEsp, Tracers, Chams, CheatUtils,\n"
    "PlayerRadar, VisibleNickname, PlayerAlarm, NearByAlert,\n"
    "PlayerHighlighter.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "8. МИНИ-КАРТЫ С ИГРОКАМИ / СУЩНОСТЯМИ\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "Xaero's, VoxelMap, JourneyMap, WorldMap, HealthIndicator\n"
    "и аналоги.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "9. МОДЫ ДЛЯ ХОДЬБЫ С ОТКРЫТЫМ GUI\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "InvMove, FreeInventory и любые аналоги."
)

FORBIDDEN_MODS_PART3 = (
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "10. ДОПОЛНИТЕЛЬНО ЗАПРЕЩЕНЫ\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "ElytraHelper, ElytraBoost, ElytraFly, ElytraPlus,\n"
    "BetterElytra, Baritone, BaritonePlus, Automatone, MineBot,\n"
    "GhostBlock, AntiGhost, CutThrough, ClickThrough,\n"
    "FastClimbing, FasterLadderClimbing, BedrockBreaker,\n"
    "PortalCracker, BarrierBreaker, PieChartRadar (абуз Shift+F3),\n"
    "Tweakeroo, TweakerMore, ToggleKeybinds, ToggleablePieChart,\n"
    "Reacharound.\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "11. PvP-АВТОМАТИЗАЦИЯ (ПОЛНЫЙ СПИСОК)\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "AutoTotem, AutoCrystal/Switcher, AutoShield, ShieldBreaker,\n"
    "AimBot, KillAura, TriggerBot, Velocity, AntiKnockback, Reach,\n"
    "HitBox+ (кроме F3+B), NoSwing, NoDelay, NoMiningCooldown,\n"
    "AutoPot, ElytraSwap, AutoSwap, AttackThroughGrass, QuickTurn,\n"
    "AntiBot, AntiHunger, AntiVelocity, AutoArmor, AutoBlock,\n"
    "AutoBow, AutoCrossbow, AutoEat + AutoGapple, AutoHeal,\n"
    "AutoLog, AutoMount, AutoPearl, AutoPortal, AutoRespawn,\n"
    "AutoRun, AutoSneak, AutoStep, AutoTool, AutoWalk, Criticals,\n"
    "FastBow, FastEat, FastFall, FastHeal, FastLadder, FastPlace,\n"
    "FastProjectile, FastUse, Fly, Glide, HighJump, Hover, Jetpack,\n"
    "Jesus, LongJump, NoClip, NoFall, NoKnockback, NoLevitation,\n"
    "NoPush, NoSlowdown, NoVoid, SafeWalk, Speed, Spider, Sprint,\n"
    "Step, Strafe, Timer, WallClimb, Nuker, Scaffold, Combat roll,\n"
    "BetterPvP, TotemCounter, NBT Tooltip, Pearl Trajectories,\n"
    "InventoryTotem, Switch Totems, Simple Hitbox,\n"
    "Leave This GoBack!, No Delay Optimizer.\n\n"
    "═══════════════════════════════════════════════════════════════\n"
    "📅 Дата последнего обновления: 12.10.2026\n"
    "👑 Актуальную версию уточняйте у администрации клана.\n"
    "═══════════════════════════════════════════════════════════════"
)

# ==========================================
# 📜 ТЕКСТ ПРАВИЛ (УСТАВ) ФРАКЦИИ
# ==========================================
RULES_TEXT = """# УСТАВ КЛАНА

---

### I. ЕДИНСТВО
Мы играем и развиваемся вместе. Взаимовыручка и командная работа — основа нашего успеха.

### II. УВАЖЕНИЕ
Общение только на уважительном уровне. Оскорбления личности и родственников запрещены. Конфликты решаем конструктивно.

### III. ЧЕСТНАЯ ИГРА
Использование читов, макросов, эксплойтов и любого запрещенного ПО запрещено. Нарушители исключаются немедленно.

### IV. ВЕРНОСТЬ КЛАНУ
Слив информации, саботаж и умышленный вред клану караются исключением без предупреждений и права на возвращение.

### V. СУБОРДИНАЦИЯ
Неподчинение вышестоящим по статусу запрещено. Приказы руководства выполняются беспрекословно.

**Иерархия (от младшего к старшему):**
• **Лотрик** — рядовой боец
• **Первый Лотрик / Верный Лотрик** — опытные воины
• **Куратор ПВП / ПВЕ** — координаторы направлений
• **Руководящий состав** — стратеги и управленцы
• **Заместитель** — второе лицо клана
• **Глава** — абсолютный лидер

---
*Соблюдение устава обязательно для всех.*"""

# ==========================================
# ИНТЕРАКТИВНОЕ МЕНЮ ДЛЯ ШАБЛОНОВ
# ==========================================
class TemplateView(discord.ui.View):
    def __init__(self, forms, current_index, author_id):
        super().__init__(timeout=300)
        self.forms = forms
        self.current_index = current_index
        self.author_id = author_id
        self.message = None
        
        self.back_button.disabled = (current_index == 0)
        self.next_button.disabled = (current_index == len(forms) - 1)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "⛔ **Это меню не ваше!** Используйте `/template`, чтобы открыть своё собственное.",
                ephemeral=True
            )
            return False
        return True

    @discord.ui.button(label="⬅️ Назад", style=discord.ButtonStyle.secondary)
    async def back_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_index -= 1
        await self.update_message(interaction)

    @discord.ui.button(label="Дальше ➡️", style=discord.ButtonStyle.primary)
    async def next_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_index += 1
        await self.update_message(interaction)

    async def update_message(self, interaction: discord.Interaction):
        self.back_button.disabled = (self.current_index == 0)
        self.next_button.disabled = (self.current_index == len(self.forms) - 1)
        
        form = self.forms[self.current_index]
        embed = discord.Embed(title=form["title"], description=form["description"], color=discord.Color.gold())
        
        for field in form["fields"]:
            embed.add_field(name=field["name"], value=field["value"], inline=field.get("inline", False))
            
        embed.set_footer(text=form.get("footer", "Lothric"))
        embed.set_author(name=f"📄 Форма {self.current_index + 1} из {len(self.forms)}")
        
        await interaction.response.edit_message(embed=embed, view=self)

    async def on_timeout(self):
        for child in self.children:
            child.disabled = True
        try:
            if self.message:
                await self.message.edit(view=self)
        except Exception:
            pass


# ==========================================
# 🏰 КНОПКИ ДЛЯ ЭМБЕДА ФРАКЦИИ (2 кнопки)
# ==========================================
class FactionsView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)  # Кнопки работают всегда (persistent)

    @discord.ui.button(
        label="🚫 Запрещённые моды",
        style=discord.ButtonStyle.danger,
        custom_id="btn_forbidden_mods"
    )
    async def forbidden_mods_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        
        await interaction.followup.send(
            f"```\n{FORBIDDEN_MODS_PART1}\n```",
            ephemeral=True
        )
        await interaction.followup.send(
            f"```\n{FORBIDDEN_MODS_PART2}\n```",
            ephemeral=True
        )
        await interaction.followup.send(
            f"```\n{FORBIDDEN_MODS_PART3}\n```",
            ephemeral=True
        )

    @discord.ui.button(
        label="📜 Правила",
        style=discord.ButtonStyle.primary,
        custom_id="btn_rules"
    )
    async def rules_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        
        await interaction.followup.send(
            f"```\n{RULES_TEXT}\n```",
            ephemeral=True
        )


# ==========================================
# ЗАГРУЗКА / СОХРАНЕНИЕ JSON
# ==========================================
def load_json(fp, default=None):
    try:
        if os.path.exists(fp):
            with open(fp, 'r', encoding='utf-8') as f: 
                return json.load(f)
    except Exception: 
        pass
    return default if default is not None else {}

def save_json(fp, data):
    try:
        with open(fp, 'w', encoding='utf-8') as f: 
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception: 
        pass

warns_data = load_json(WARNS_FILE, {})

# ==========================================
# УПРАВЛЕНИЕ РОЛЯМИ
# ==========================================
def has_combat_role(member):
    return bool({r.id for r in member.roles} & COMBAT_ROLES)

async def give_fan_role_if_needed(member):
    if ROLE_FAN_ID == 0 or has_combat_role(member): return
    fan_role = member.guild.get_role(ROLE_FAN_ID)
    if not fan_role or fan_role in member.roles: return
    try:
        await member.add_roles(fan_role, reason="Автоматическая выдача роли 'Фанат'")
        await send_log_embed("🎭 Роль 'Фанат' выдана", f"У {member.mention}", discord.Color.green(),
            [("Игрок", member.mention, True), ("Причина", "Нет боевых ролей", False)], member.display_avatar.url)
    except Exception as e: 
        print(f"❌ Ошибка выдачи роли 'Фанат': {e}")

async def remove_fan_role_if_needed(member):
    if ROLE_FAN_ID == 0: return
    fan_role = member.guild.get_role(ROLE_FAN_ID)
    if not fan_role or fan_role not in member.roles: return
    if has_combat_role(member):
        try:
            await member.remove_roles(fan_role, reason="Получена боевая роль")
            await send_log_embed("🎭 Роль 'Фанат' снята", f"У {member.mention}", discord.Color.purple(),
                [("Игрок", member.mention, True), ("Причина", "Получена боевая роль", False)], member.display_avatar.url)
        except Exception as e: 
            print(f"❌ Ошибка снятия роли 'Фанат': {e}")

# ==========================================
# ПРОВЕРКИ ПРАВ
# ==========================================
def is_owner_check(c): return (c.user if hasattr(c, 'user') else c.author).id == BOT_OWNER_ID
def is_admin_check(c): return (c.user if hasattr(c, 'user') else c.author).id in ADMIN_IDS
def is_mod_check(c): return (c.user if hasattr(c, 'user') else c.author).id in MOD_IDS
def is_mod_or_admin_check(c): return is_admin_check(c) or is_mod_check(c)

def owner_only():
    return commands.check(lambda c: is_owner_check(c) or exec('raise commands.CheckFailure("⛔ Только создатель бота!")'))
def admin_only():
    return commands.check(lambda c: is_admin_check(c) or exec('raise commands.CheckFailure("⛔ Только администраторы!")'))
def mod_or_admin():
    return commands.check(lambda c: is_mod_or_admin_check(c) or exec('raise commands.CheckFailure("⛔ Только модераторы и администраторы!")'))

def can_use_template(member):
    return bool({r.id for r in member.roles} & {ROLE_HEAD_ID, ROLE_DEPUTY_ID, ROLE_FIRST_LOTHRICK_ID})

# ==========================================
# ЛОГИРОВАНИЕ
# ==========================================
async def get_audit_log_info(guild, action_type, target_id, limit=5):
    try:
        async for entry in guild.audit_logs(action=action_type, limit=limit):
            if entry.target.id == target_id: 
                return {"user": entry.user.mention if entry.user else "Неизвестно", "reason": entry.reason or "Не указана"}
    except Exception: 
        pass
    return {"user": "Неизвестно", "reason": "Не указана"}

async def send_log_embed(title, description, color, fields=None, thumbnail=None, footer=None):
    if LOG_CHANNEL_ID == 0: return
    ch = bot.get_channel(LOG_CHANNEL_ID)
    if not ch: return
    
    now = datetime.datetime.now(timezone.utc)
    embed = discord.Embed(title=title, description=description[:2048], color=color, timestamp=now)
    if fields:
        for n, v, i in fields: embed.add_field(name=n[:256], value=str(v)[:1024], inline=i)
    if thumbnail: embed.set_thumbnail(url=thumbnail)
    
    embed.add_field(name="🕐 Время", value=f"<t:{int(now.timestamp())}:F>", inline=True)
    embed.add_field(name="⏳ Относительно", value=f"<t:{int(now.timestamp())}:R>", inline=True)
    if footer: embed.set_footer(text=footer[:2048])
    
    try: await ch.send(embed=embed)
    except Exception: pass

def get_member_status(member, with_emoji=False):
    role_ids = {r.id for r in member.roles}
    sm = [(ROLE_HEAD_ID, "👑 Глава" if with_emoji else "Глава"), 
          (ROLE_DEPUTY_ID, "⭐ Заместитель" if with_emoji else "Заместитель"),
          (ROLE_FIRST_LOTHRICK_ID, "🔥 Первый лотрик" if with_emoji else "Первый лотрик"), 
          (ROLE_LOTHRICK_ID, "⚔️ Лотрик" if with_emoji else "Лотрик"),
          (ROLE_OATH_BEARER_ID, "🛡️ Носитель клятвы" if with_emoji else "Носитель клятвы")]
    for rid, s in sm:
        if rid != 0 and rid in role_ids: return s
    return None

# ==========================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ (ВАРНЫ)
# ==========================================
def get_user_warns(uid): return warns_data.get(str(uid), {}).get("warns", [])

def get_next_warn_id(uid):
    w = get_user_warns(uid)
    return max(x["id"] for x in w) + 1 if w else 1

def add_warn(uid, mid, reason):
    u = str(uid)
    if u not in warns_data: warns_data[u] = {"warns": []}
    w = {"id": get_next_warn_id(uid), "reason": reason, "by": mid, "date": datetime.datetime.now(timezone.utc).isoformat()}
    warns_data[u]["warns"].append(w)
    save_json(WARNS_FILE, warns_data)
    return w

def remove_warn(uid, wid):
    u = str(uid)
    if u not in warns_data: return False
    for i, w in enumerate(warns_data[u]["warns"]):
        if w["id"] == wid: 
            warns_data[u]["warns"].pop(i)
            save_json(WARNS_FILE, warns_data)
            return True
    return False

def clear_warns(uid):
    u = str(uid)
    if u in warns_data: 
        warns_data[u]["warns"] = []
        save_json(WARNS_FILE, warns_data)
        return True
    return False

# ==========================================
# СОБЫТИЯ
# ==========================================
@bot.event
async def on_ready():
    # Регистрируем persistent view для кнопок фракции (чтобы работали после перезапуска)
    bot.add_view(FactionsView())
    
    print(f'✅ Бот Lothric запущен!')
    print(f' {bot.user}')
    try:
        synced = await bot.tree.sync()
        print(f'✅ Синхронизировано {len(synced)} слэш-команд')
    except Exception as e: 
        print(f'❌ Ошибка синхронизации: {e}')

@bot.event
async def on_member_join(member):
    await give_fan_role_if_needed(member)
    age = discord.utils.utcnow() - member.created_at
    await send_log_embed("📥 Участник зашёл", f"{member.mention}", discord.Color.green(),
        [("Пользователь", f"{member.name} ({member.id})", True), ("Возраст аккаунта", f"{age.days} дней", True)], member.display_avatar.url)

@bot.event
async def on_member_remove(member):
    roles = ", ".join([r.mention for r in member.roles if r.name != "@everyone"][:20]) or "Нет"
    t = f"{(discord.utils.utcnow() - member.joined_at).days} дней" if member.joined_at else "?"
    await send_log_embed("📤 Участник вышел", f"{member.name}", discord.Color.dark_grey(), [("Был на сервере", t, True), ("Роли", roles[:1024], False)], member.display_avatar.url)

@bot.event
async def on_member_update(before, after):
    if before.nick != after.nick:
        await send_log_embed("📝 Ник изменён", f"{after.mention}", discord.Color.blue(), [("До", before.nick or "-", True), ("После", after.nick or "-", True)], after.display_avatar.url)
    if before.roles != after.roles:
        added = [r for r in after.roles if r not in before.roles]
        removed = [r for r in before.roles if r not in after.roles]
        ai = await get_audit_log_info(after.guild, discord.AuditLogAction.member_role_update, after.id)
        if added:
            await send_log_embed("➕ Роль выдана", f"{after.mention}", discord.Color.green(), [("Роль", added[0].mention, True), ("Выдал", ai["user"], True)], after.display_avatar.url)
            await remove_fan_role_if_needed(after)
        if removed:
            await send_log_embed("➖ Роль снята", f"{after.mention}", discord.Color.red(), [("Роль", removed[0].mention, True), ("Снял", ai["user"], True)], after.display_avatar.url)
            await give_fan_role_if_needed(after)

@bot.event
async def on_member_ban(guild, user):
    ai = await get_audit_log_info(guild, discord.AuditLogAction.ban, user.id)
    await send_log_embed("🔨 Бан", f"{user.name}", discord.Color.dark_red(), [("Забанил", ai["user"], True), ("Причина", ai["reason"], False)], user.display_avatar.url)

@bot.event
async def on_member_unban(guild, user):
    ai = await get_audit_log_info(guild, discord.AuditLogAction.unban, user.id)
    await send_log_embed("✅ Разбан", f"{user.name}", discord.Color.green(), [("Разбанил", ai["user"], True)], user.display_avatar.url)

@bot.event
async def on_message_delete(message):
    if message.author.bot or not message.guild: return
    ai = await get_audit_log_info(message.guild, discord.AuditLogAction.message_delete, message.author.id)
    await send_log_embed("🗑️ Сообщение удалено", f"{message.author.mention}", discord.Color.red(), 
        [("Канал", message.channel.mention, True), ("Удалил", ai["user"], True), ("Текст", f"```{message.content[:1024]}```" if message.content else "Вложение или пустое сообщение", False)], 
        message.author.display_avatar.url)

@bot.event
async def on_message_edit(before, after):
    if before.author.bot or before.content == after.content or not before.guild: return
    await send_log_embed("✏️ Сообщение изменено", f"{before.author.mention}", discord.Color.orange(), 
        [("Канал", before.channel.mention, True), ("Ссылка", f"[Перейти]({after.jump_url})", True), 
         ("До", f"```{before.content[:500]}```" if before.content else "-", False), 
         ("После", f"```{after.content[:500]}```" if after.content else "-", False)], 
        before.author.display_avatar.url)

@bot.event
async def on_guild_channel_create(channel):
    ai = await get_audit_log_info(channel.guild, discord.AuditLogAction.channel_create, channel.id)
    await send_log_embed("➕ Канал создан", f"#{channel.name}", discord.Color.green(), [("Создал", ai["user"], True)])

@bot.event
async def on_guild_channel_delete(channel):
    ai = await get_audit_log_info(channel.guild, discord.AuditLogAction.channel_delete, channel.id)
    await send_log_embed("🗑️ Канал удалён", f"#{channel.name}", discord.Color.red(), [("Удалил", ai["user"], True)])

@bot.event
async def on_guild_role_create(role):
    ai = await get_audit_log_info(role.guild, discord.AuditLogAction.role_create, role.id)
    await send_log_embed("➕ Роль создана", f"@{role.name}", discord.Color.green(), [("Создал", ai["user"], True)])

@bot.event
async def on_guild_role_delete(role):
    ai = await get_audit_log_info(role.guild, discord.AuditLogAction.role_delete, role.id)
    await send_log_embed("🗑️ Роль удалена", f"@{role.name}", discord.Color.red(), [("Удалил", ai["user"], True)])

@bot.event
async def on_message(message):
    if message.author.bot or not message.guild: 
        await bot.process_commands(message)
        return
    
    is_priv = message.author.id in ADMIN_IDS or message.author.id in MOD_IDS
    if not is_priv:
        content = message.content.lower()
        deleted = False
        reason = ""
        
        for word in FORBIDDEN_WORDS:
            if word in content:
                await message.delete()
                reason = f"Слово: `{word}`"
                deleted = True
                try: await message.author.send(f"Сообщение удалено: {reason}")
                except Exception: pass
                break
                
        if not deleted:
            ct = time.time()
            um = spam_tracker[message.author.id]
            um[:] = [(m, t) for m, t in um if ct - t < SPAM_TIME_WINDOW]
            um.append((content, ct))
            
            if sum(1 for m, _ in um if m == content) >= SPAM_THRESHOLD:
                await message.delete()
                reason = "Спам"
                deleted = True
                try: await message.author.timeout(datetime.timedelta(minutes=5), reason="Спам")
                except Exception: pass
                
            if not um:
                del spam_tracker[message.author.id]

        if deleted:
            await send_log_embed("🛡️ Автомодерация", f"{message.author.mention}", discord.Color.dark_orange(), 
                [("Канал", message.channel.mention, True), ("Причина", reason, False)])
            return
            
    await bot.process_commands(message)

@bot.event
async def on_command_error(ctx, error):
    error_map = {
        commands.CheckFailure: str(error),
        commands.MissingPermissions: "⛔ Нет прав!",
        commands.MissingRequiredArgument: "⚠️ Не все аргументы указаны!",
        commands.MemberNotFound: "❌ Участник не найден!",
        commands.RoleNotFound: "❌ Роль не найдена!"
    }
    for et, msg in error_map.items():
        if isinstance(error, et): 
            await ctx.send(msg, ephemeral=True)
            return

@bot.tree.error
async def on_app_command_error(interaction, error):
    msg = "❌ Произошла ошибка."
    if isinstance(error, app_commands.CheckFailure): msg = str(error)
    try:
        if interaction.response.is_done(): 
            await interaction.followup.send(msg, ephemeral=True)
        else: 
            await interaction.response.send_message(msg, ephemeral=True)
    except Exception: pass

# ==========================================
# КОМАНДЫ: ИНФОРМАЦИЯ И ШАБЛОНЫ
# ==========================================

@bot.hybrid_command(description="🧹 Очистить чат (удалить от 1 до 250 сообщений)")
@mod_or_admin()
async def clear(ctx, amount: int):
    if amount < 1 or amount > 250:
        await ctx.send("❌ Количество сообщений должно быть от 1 до 250.", ephemeral=True)
        return
    
    try:
        deleted = await ctx.channel.purge(limit=amount + 1, check=lambda m: not m.pinned)
        msg = await ctx.send(f"✅ Успешно удалено **{len(deleted) - 1}** сообщений.", ephemeral=True)
        await asyncio.sleep(3)
        await msg.delete()
    except discord.Forbidden:
        await ctx.send("❌ У бота нет прав на удаление сообщений в этом канале.", ephemeral=True)
    except Exception as e:
        await ctx.send(f"❌ Ошибка при очистке: {e}", ephemeral=True)


@bot.hybrid_command(description="ℹ️ Полная информация о клане Lothric")
async def linfo(ctx):
    await ctx.defer(ephemeral=True)
    
    try:
        embed = discord.Embed(title="🏰 Информация о клане Lothric", color=discord.Color.gold())
        
        if ctx.guild.icon:
            embed.set_thumbnail(url=ctx.guild.icon.url)
        
        embed.add_field(
            name="👥 Состав клана",
            value="Для просмотра полного списка участников, их рангов и статусов используйте команду:\n👉 `/list`",
            inline=False
        )
        
        embed.add_field(
            name="📍 Координаты (База и фермы)",
            value=(
                "• **Главная база:** X: 0, Y: 64, Z: 0\n"
                "• **Ферма железа:** X: 100, Y: 60, Z: -100\n"
                "• **Ферма опыта:** X: -50, Y: 30, Z: 50\n"
                "• **Склад:** X: 10, Y: 65, Z: 10\n\n"
                "*⚠️ Актуальные координаты уточняйте у Заместителей или Первых лотриков.*"
            ),
            inline=False
        )
        
        embed.add_field(
            name="⚙️ Основные доступные команды",
            value=(
                "`/help` — Полный список команд\n"
                "`/whoami` — Показать свои права\n"
                "`/template` — Меню шаблонов заявок\n"
                "`/linfo` — Эта информация"
            ),
            inline=False
        )
        
        embed.set_footer(text="Lothric • Дисциплина, Честь, Победа")
        
        await ctx.send(embed=embed, ephemeral=True)
        
    except Exception as e:
        await ctx.send(f"❌ Ошибка при загрузке информации: {e}", ephemeral=True)


# ==========================================
# 🏰 КОМАНДА ОТПРАВКИ ЭМБЕДА ФРАКЦИИ (2 кнопки)
# ==========================================
@bot.hybrid_command(description="📋 Отправить информационный эмбед фракции (админ+)")
@admin_only()
async def send_factions(ctx, channel: discord.TextChannel = None):
    """Отправляет эмбед с кнопками в указанный канал (или в текущий)"""
    
    target_channel = channel or ctx.channel
    
    embed = discord.Embed(
        title="🏰 Основная информация",
        description=(
            "Добро пожаловать в информационный центр фракции!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "Используйте кнопку ниже, чтобы получить нужную информацию:\n\n"
            "🚫 **Запрещённые моды**\n\n"
            "⚠️ Нарушение правил = кик из фракции без предупреждения"
        ),
        color=discord.Color.gold()
    )
    
    if ctx.guild.icon:
        embed.set_thumbnail(url=ctx.guild.icon.url)
    
    embed.set_footer(text="Lothric • Дисциплина, Честь, Победа")
    
    # Создаём View с двумя кнопками
    view = FactionsView()
    
    try:
        await target_channel.send(embed=embed, view=view)
        await ctx.send(f"✅ Эмбед отправлен в канал {target_channel.mention}", ephemeral=True)
    except Exception as e:
        await ctx.send(f"❌ Ошибка: {e}", ephemeral=True)


@bot.hybrid_command(description="📝 Показать интерактивное меню шаблонов заявок (Первый лотрик+)")
async def template(ctx):
    if not can_use_template(ctx.author):
        await ctx.send("⛔ Эту команду могут использовать только **Первый лотрик** и выше!", ephemeral=True)
        return
    
    first_form = APPLICATION_FORMS[0]
    embed = discord.Embed(title=first_form["title"], description=first_form["description"], color=discord.Color.gold())
    
    for field in first_form["fields"]:
        embed.add_field(name=field["name"], value=field["value"], inline=field.get("inline", False))
        
    embed.set_footer(text=first_form.get("footer", "Lothric"))
    embed.set_author(name=f"📄 Форма 1 из {len(APPLICATION_FORMS)}")
    
    view = TemplateView(APPLICATION_FORMS, current_index=0, author_id=ctx.author.id)
    
    msg = await ctx.send(embed=embed, view=view, ephemeral=True)
    view.message = msg

# ==========================================
# МОДЕРАЦИЯ
# ==========================================
@bot.hybrid_command(description="🔨 Забанить участника (модератор+)")
@mod_or_admin()
async def ban(ctx, member: discord.Member, *, reason: str = "Не указана"):
    await member.ban(reason=reason)
    await ctx.send(f"🔨 **{member}** забанен. Причина: *{reason}*", ephemeral=True)

@bot.hybrid_command(description="👢 Кикнуть участника (модератор+)")
@mod_or_admin()
async def kick(ctx, member: discord.Member, *, reason: str = "Не указана"):
    await member.kick(reason=reason)
    await ctx.send(f"👢 **{member}** кикнут. Причина: *{reason}*", ephemeral=True)

@bot.hybrid_command(description="🤐 Выдать мут участнику (модератор+)")
@mod_or_admin()
async def mute(ctx, member: discord.Member, minutes: int = 10, *, reason: str = "Не указана"):
    await member.timeout(datetime.timedelta(minutes=minutes), reason=reason)
    await ctx.send(f"🤐 **{member}** получил мут на **{minutes} мин**", ephemeral=True)

@bot.hybrid_command(description="🎭 Выдать или снять роль (модератор+)")
@mod_or_admin()
async def role(ctx, member: discord.Member, role: discord.Role):
    if role in member.roles:
        await member.remove_roles(role)
        await ctx.send(f"📉 Роль **{role.name}** снята с **{member}**", ephemeral=True)
        await give_fan_role_if_needed(member)
    else:
        await member.add_roles(role)
        await ctx.send(f"📈 Роль **{role.name}** выдана **{member}**", ephemeral=True)
        await remove_fan_role_if_needed(member)

@bot.hybrid_command(description="📨 Отправить ЛС участнику (модератор+)")
@mod_or_admin()
async def dm(ctx, member: discord.Member, *, message: str):
    try:
        await member.send(f"**Сообщение от администрации Lothric:**\n{message}")
        await ctx.send(f"✅ Отправлено **{member}**", ephemeral=True)
    except Exception: 
        await ctx.send(f"❌ Не удалось отправить ЛС **{member}** (возможно, ЛС закрыты)", ephemeral=True)

@bot.hybrid_command(description="📢 Рассылка всем с ролью (админ+)")
@admin_only()
async def dmrole(ctx, role: discord.Role, *, message: str):
    members = [m for m in ctx.guild.members if role in m.roles and not m.bot]
    if not members: 
        await ctx.send("❌ Нет участников с этой ролью", ephemeral=True)
        return
    
    await ctx.send(f"📤 Начало рассылки **{len(members)}** участникам...", ephemeral=True)
    s = f = 0
    for m in members:
        try: 
            await m.send(f"**Сообщение от администрации Lothric:**\n{message}")
            s += 1
            await asyncio.sleep(0.5)
        except Exception: 
            f += 1
            
    await ctx.send(f"✅ Рассылка завершена.\nУспешно: **{s}**\nОшибок: **{f}**", ephemeral=True)

@bot.hybrid_command(description="👥 Список состава клана (модератор+)")
@mod_or_admin()
async def list(ctx):
    ml = []
    for m in ctx.guild.members:
        if m.bot: continue
        status = get_member_status(m, with_emoji=False)
        if status is None: continue
        ml.append((m, status))
        
    if not ml: 
        await ctx.send("❌ Нет участников со статусами", ephemeral=True)
        return
        
    p = {"Глава": 1, "Заместитель": 2, "Первый лотрик": 3, "Лотрик": 4, "Носитель клятвы": 5}
    ml.sort(key=lambda x: p.get(x[1], 999))
    
    lines = [f"**📜 Список состава** ({len(ml)} чел.):\n"] + [f"• **{m.display_name}** — {s}" for m, s in ml]
    fm = "\n".join(lines)
    
    if len(fm) <= 2000: 
        await ctx.send(fm, ephemeral=True)
    else:
        for i in range(0, len(lines), 50): 
            await ctx.send("\n".join(lines[i:i+50]), ephemeral=True)

# ==========================================
# ЛОГИ
# ==========================================
@bot.hybrid_command(description="🧪 Тест канала логов (админ+)")
@admin_only()
async def testlog(ctx):
    await send_log_embed("🧪 Тест логов", "Система работает корректно ✅", discord.Color.blue(), [("Статус", "OK", True)])
    await ctx.send("✅ Тестовое сообщение отправлено в канал логов.", ephemeral=True)

@bot.hybrid_command(description="📊 Статистика логов (админ+)")
@admin_only()
async def logstats(ctx):
    ch = bot.get_channel(LOG_CHANNEL_ID)
    if not ch: 
        await ctx.send("❌ Канал логов не найден", ephemeral=True)
        return
        
    ec = {}
    async for m in ch.history(limit=100):
        if m.embeds: 
            t = m.embeds[0].title
            ec[t] = ec.get(t, 0) + 1
            
    embed = discord.Embed(title="📊 Статистика логов (последние 100)", color=discord.Color.blue())
    for e, c in sorted(ec.items(), key=lambda x: x[1], reverse=True)[:10]: 
        embed.add_field(name=e, value=f"`{c}` раз", inline=False)
    await ctx.send(embed=embed, ephemeral=True)

# ==========================================
# ВАРНЫ
# ==========================================
@bot.hybrid_command(description="⚠️ Выдать предупреждение (модератор+)")
@mod_or_admin()
async def warn(ctx, member: discord.Member, *, reason: str = "Не указана"):
    if member.bot: 
        await ctx.send("❌ Нельзя выдать варн боту!", ephemeral=True)
        return
    if member.id in ADMIN_IDS and ctx.author.id != BOT_OWNER_ID: 
        await ctx.send("⛔ Нельзя выдавать варны администраторам!", ephemeral=True)
        return
        
    w = add_warn(member.id, ctx.author.id, reason)
    wc = len(get_user_warns(member.id))
    
    embed = discord.Embed(title=f"⚠️ Варн #{w['id']}", description=f"Выдан: {member.mention}", color=discord.Color.orange(), timestamp=datetime.datetime.now(timezone.utc))
    embed.add_field(name="Причина", value=reason, inline=False)
    embed.add_field(name="Варнов всего", value=f"**{wc}**/{WARN_LIMIT}", inline=True)
    embed.add_field(name="Модератор", value=ctx.author.mention, inline=True)
    embed.set_thumbnail(url=member.display_avatar.url)
    await ctx.send(embed=embed)
    
    try: await member.send(f"**⚠️ Вы получили предупреждение на сервере Lothric**\n\n**#{w['id']}** — {reason}\nМодератор: {ctx.author.display_name}\nВарнов: {wc}/{WARN_LIMIT}")
    except Exception: pass
    
    await send_log_embed("⚠️ Варн выдан", f"#{w['id']} {member.mention}", discord.Color.orange(), [("Игрок", member.mention, True), ("Модератор", ctx.author.mention, True), ("Варнов", f"{wc}/{WARN_LIMIT}", True), ("Причина", reason, False)], member.display_avatar.url)
    
    if wc >= WARN_LIMIT:
        action_text = "кикаем" if WARN_ACTION == "kick" else "баним"
        await ctx.send(f"🚨 {member.mention} набрал {WARN_LIMIT} варнов — {action_text}!")
        try:
            if WARN_ACTION == "ban": await member.ban(reason=f"Автоматическое наказание: {WARN_LIMIT} варнов")
            else: await member.kick(reason=f"Автоматическое наказание: {WARN_LIMIT} варнов")
            clear_warns(member.id)
        except Exception as e: 
            await ctx.send(f"❌ Ошибка при автоматическом наказании: {e}")
            
        await send_log_embed("🚨 Автоматическое наказание", f"{member.mention} {action_text}", discord.Color.dark_red(), [("Игрок", member.mention, True), ("Действие", WARN_ACTION.upper(), True), ("Варнов было", str(wc), True)], member.display_avatar.url)

@bot.hybrid_command(description="📋 Посмотреть варны игрока (модератор+)")
@mod_or_admin()
async def warnings(ctx, member: discord.Member):
    uw = get_user_warns(member.id)
    if not uw:
        embed = discord.Embed(title=f"📋 {member.display_name}", description="✅ Чисто! Предупреждений нет.", color=discord.Color.green())
        embed.set_thumbnail(url=member.display_avatar.url)
        await ctx.send(embed=embed, ephemeral=True)
        return
        
    embed = discord.Embed(title=f"⚠️ {member.display_name}", description=f"Варнов: **{len(uw)}**/{WARN_LIMIT}", color=discord.Color.orange())
    embed.set_thumbnail(url=member.display_avatar.url)
    for w in uw[:10]:
        mod = ctx.guild.get_member(int(w["by"]))
        d = datetime.datetime.fromisoformat(w["date"]).strftime("%d.%m.%Y %H:%M")
        embed.add_field(name=f"#{w['id']} — {d}", value=f"**Причина:** {w['reason']}\n**Модератор:** {mod.mention if mod else '?'}", inline=False)
    await ctx.send(embed=embed, ephemeral=True)

@bot.hybrid_command(description="✅ Снять варн (админ+)")
@admin_only()
async def unwarn(ctx, member: discord.Member, warn_id: int):
    if remove_warn(member.id, warn_id):
        await ctx.send(f"✅ Варн #{warn_id} снят с {member.mention}", ephemeral=True)
        await send_log_embed("✅ Варн снят", f"#{warn_id} снят с {member.mention}", discord.Color.green(), [("Игрок", member.mention, True), ("Снял", ctx.author.mention, True)])
    else: 
        await ctx.send("❌ Варн с таким ID не найден", ephemeral=True)

@bot.hybrid_command(description="🧹 Очистить все варны (админ+)")
@admin_only()
async def clearwarns(ctx, member: discord.Member):
    c = len(get_user_warns(member.id))
    if not c: 
        await ctx.send("⚠️ У игрока нет варнов", ephemeral=True)
        return
        
    clear_warns(member.id)
    await ctx.send(f"✅ Очищено {c} варнов у {member.mention}", ephemeral=True)
    await send_log_embed("🧹 Все варны очищены", f"У {member.mention} очищено {c} варнов", discord.Color.green(), [("Игрок", member.mention, True), ("Очистил", ctx.author.mention, True), ("Варнов было", str(c), True)])

# ==========================================
# СОЗДАТЕЛЬ
# ==========================================
@bot.hybrid_command(description="🔴 Выключить бота (создатель)")
@owner_only()
async def shutdown(ctx):
    await ctx.send("🔴 Выключение бота...", ephemeral=True)
    await bot.close()

@bot.hybrid_command(description="🔄 Перезагрузить данные бота из файлов (создатель)")
@owner_only()
async def reload(ctx):
    global warns_data
    warns_data = load_json(WARNS_FILE, {})
    await ctx.send("✅ Данные успешно перезагружены из JSON файлов.", ephemeral=True)

@bot.hybrid_command(description="➕ Добавить администратора по ID (создатель)")
@owner_only()
async def addadmin(ctx, user_id: int):
    if user_id not in ADMIN_IDS: 
        ADMIN_IDS.append(user_id)
        await ctx.send(f"✅ Пользователь с ID `{user_id}` добавлен в список администраторов.", ephemeral=True)
    else: 
        await ctx.send("❌ Этот пользователь уже является администратором.", ephemeral=True)

@bot.hybrid_command(description="➕ Добавить модератора по ID (создатель)")
@owner_only()
async def addmod(ctx, user_id: int):
    if user_id not in MOD_IDS: 
        MOD_IDS.append(user_id)
        await ctx.send(f"✅ Пользователь с ID `{user_id}` добавлен в список модераторов.", ephemeral=True)
    else: 
        await ctx.send("❌ Этот пользователь уже является модератором.", ephemeral=True)

@bot.hybrid_command(description="👤 Показать свои права (все)")
async def whoami(ctx):
    r = []
    if is_owner_check(ctx): r.append("👑 Создатель")
    if is_admin_check(ctx): r.append("🛡️ Админ")
    if is_mod_check(ctx): r.append("🔹 Модератор")
    if not r: r.append("👥 Участник")
    await ctx.send(f"**{ctx.author.display_name}**: " + ", ".join(r), ephemeral=True)

@bot.hybrid_command(name='help', description="📖 Показать список всех команд (все)")
async def custom_help(ctx):
    embed = discord.Embed(title="📖 Команды клана Lothric", color=discord.Color.blue())
    ip = is_mod_or_admin_check(ctx)
    ia = is_admin_check(ctx)
    io = is_owner_check(ctx)
    
    embed.add_field(name="👥 Общие", value="`/help`, `/whoami`, `/template`, `/linfo`", inline=False)
    if ip: embed.add_field(name="🔹 Модерация", value="`/ban`, `/kick`, `/mute`, `/role`, `/dm`, `/list`, `/warn`, `/warnings`, `/clear`", inline=False)
    if ia: embed.add_field(name="🛡️ Администратор", value="`/dmrole`, `/unwarn`, `/clearwarns`, `/testlog`, `/logstats`, `/send_factions`", inline=False)
    if io: embed.add_field(name="👑 Создатель", value="`/shutdown`, `/reload`, `/addadmin`, `/addmod`", inline=False)
    
    embed.set_footer(text="Lothric • PvP клан • Дисциплина и честь")
    await ctx.send(embed=embed, ephemeral=True)

bot.run('MTU3OTQ2ODQ5Mjc4MzIzMTEwMA.GyEONU.c6AOruLq_7Dc7O8Frlv6uwntShxK5mNc5ZobHg')