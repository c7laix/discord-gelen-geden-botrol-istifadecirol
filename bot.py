import discord
from discord.ext import commands
from discord import app_commands
import json
import os

# ─── Config ───────────────────────────────────────────────────────────────────
CONFIG_FILE = "config.json"

def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_config(data: dict):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ─── Bot setup ────────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree


# ─── Helper ───────────────────────────────────────────────────────────────────
def get_guild_config(guild_id: int) -> dict:
    cfg = load_config()
    return cfg.get(str(guild_id), {})

def set_guild_config(guild_id: int, key: str, value):
    cfg = load_config()
    gid = str(guild_id)
    if gid not in cfg:
        cfg[gid] = {}
    cfg[gid][key] = value
    save_config(cfg)

def get_display_name(member: discord.Member, use_real_name: bool) -> str:
    """use_real_name=True → display_name (server nickname / global name),
       use_real_name=False → username (handle)"""
    if use_real_name:
        return member.display_name
    return member.name  # unique username


# ─── Events ───────────────────────────────────────────────────────────────────
@bot.event
async def on_ready():
    await tree.sync()
    print(f"✅  Bot hazırdır: {bot.user} ({bot.user.id})")


@bot.event
async def on_member_join(member: discord.Member):
    guild = member.guild
    cfg = get_guild_config(guild.id)

    # ── Rol ver ──────────────────────────────────────────────────────────────
    if member.bot:
        bot_role_id = cfg.get("bot_role_id")
        if bot_role_id:
            role = guild.get_role(int(bot_role_id))
            if role:
                try:
                    await member.add_roles(role, reason="Avtomatik bot rolu")
                except discord.Forbidden:
                    pass
    else:
        join_role_id = cfg.get("join_role_id")
        if join_role_id:
            role = guild.get_role(int(join_role_id))
            if role:
                try:
                    await member.add_roles(role, reason="Avtomatik qatılma rolu")
                except discord.Forbidden:
                    pass

    # ── Bildiriş göndər ──────────────────────────────────────────────────────
    join_channel_id = cfg.get("join_channel_id")
    if not join_channel_id:
        return

    channel = guild.get_channel(int(join_channel_id))
    if not channel:
        return

    use_real = cfg.get("use_real_name", False)
    name = get_display_name(member, use_real)
    member_count = guild.member_count

    embed = discord.Embed(
        title="👋  Yeni Üzv!",
        description=f"**{name}** serverə qatıldı!",
        color=discord.Color.green()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="İstifadəçi", value=member.mention, inline=True)
    embed.add_field(name="Hesab yaradıldı", value=discord.utils.format_dt(member.created_at, "R"), inline=True)
    embed.set_footer(text=f"Cəmi üzv sayı: {member_count}")

    await channel.send(embed=embed)


@bot.event
async def on_member_remove(member: discord.Member):
    guild = member.guild
    cfg = get_guild_config(guild.id)

    leave_channel_id = cfg.get("leave_channel_id")
    if not leave_channel_id:
        return

    channel = guild.get_channel(int(leave_channel_id))
    if not channel:
        return

    use_real = cfg.get("use_real_name", False)
    name = get_display_name(member, use_real)
    member_count = guild.member_count

    embed = discord.Embed(
        title="🚪  Üzv Ayrıldı",
        description=f"**{name}** serverdən ayrıldı.",
        color=discord.Color.red()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="İstifadəçi", value=str(member), inline=True)
    embed.add_field(name="Serverə qatılma tarixi",
                    value=discord.utils.format_dt(member.joined_at, "R") if member.joined_at else "—",
                    inline=True)
    embed.set_footer(text=f"Cəmi üzv sayı: {member_count}")

    await channel.send(embed=embed)


# ─── Slash əmrlər ─────────────────────────────────────────────────────────────

# /set-join-channel
@tree.command(name="set-join-channel", description="Qatılma bildirişləri üçün kanal təyin et")
@app_commands.describe(channel="Bildirişlər bu kanala göndəriləcək")
@app_commands.checks.has_permissions(administrator=True)
async def set_join_channel(interaction: discord.Interaction, channel: discord.TextChannel):
    set_guild_config(interaction.guild_id, "join_channel_id", channel.id)
    await interaction.response.send_message(
        f"✅  Qatılma kanalı **{channel.mention}** olaraq təyin edildi.", ephemeral=True
    )


# /set-leave-channel
@tree.command(name="set-leave-channel", description="Ayrılma bildirişləri üçün kanal təyin et")
@app_commands.describe(channel="Bildirişlər bu kanala göndəriləcək")
@app_commands.checks.has_permissions(administrator=True)
async def set_leave_channel(interaction: discord.Interaction, channel: discord.TextChannel):
    set_guild_config(interaction.guild_id, "leave_channel_id", channel.id)
    await interaction.response.send_message(
        f"✅  Ayrılma kanalı **{channel.mention}** olaraq təyin edildi.", ephemeral=True
    )


# /set-name-style
@tree.command(name="set-name-style", description="Bildirişdə göstəriləcək ad növünü seç")
@app_commands.describe(style="username = istifadəçi adı (@handle) | realname = görünən ad / ləqəb")
@app_commands.choices(style=[
    app_commands.Choice(name="İstifadəçi adı (@handle)", value="username"),
    app_commands.Choice(name="Real / görünən ad",        value="realname"),
])
@app_commands.checks.has_permissions(administrator=True)
async def set_name_style(interaction: discord.Interaction, style: app_commands.Choice[str]):
    use_real = (style.value == "realname")
    set_guild_config(interaction.guild_id, "use_real_name", use_real)
    label = "Real / görünən ad" if use_real else "İstifadəçi adı (@handle)"
    await interaction.response.send_message(
        f"✅  Ad növü **{label}** olaraq təyin edildi.", ephemeral=True
    )


# /set-join-role
@tree.command(name="set-join-role", description="Serverə qatılan istifadəçilərə avtomatik veriləcək rolu seç")
@app_commands.describe(role="Bu rol yeni üzvlərə avtomatik veriləcək")
@app_commands.checks.has_permissions(administrator=True)
async def set_join_role(interaction: discord.Interaction, role: discord.Role):
    set_guild_config(interaction.guild_id, "join_role_id", role.id)
    await interaction.response.send_message(
        f"✅  Qatılma rolu **{role.mention}** olaraq təyin edildi.", ephemeral=True
    )


# /set-bot-role
@tree.command(name="set-bot-role", description="Serverə qatılan botlara avtomatik veriləcək rolu seç")
@app_commands.describe(role="Bu rol yeni botlara avtomatik veriləcək")
@app_commands.checks.has_permissions(administrator=True)
async def set_bot_role(interaction: discord.Interaction, role: discord.Role):
    set_guild_config(interaction.guild_id, "bot_role_id", role.id)
    await interaction.response.send_message(
        f"✅  Bot rolu **{role.mention}** olaraq təyin edildi.", ephemeral=True
    )


# /settings — Mövcud tənzimləmələri göstər
@tree.command(name="settings", description="Botun cari tənzimləmələrini göstər")
@app_commands.checks.has_permissions(administrator=True)
async def settings(interaction: discord.Interaction):
    guild = interaction.guild
    cfg = get_guild_config(guild.id)

    def ch(key):
        cid = cfg.get(key)
        if cid:
            c = guild.get_channel(int(cid))
            return c.mention if c else f"❌ Silinmiş kanal ({cid})"
        return "—"

    def rl(key):
        rid = cfg.get(key)
        if rid:
            r = guild.get_role(int(rid))
            return r.mention if r else f"❌ Silinmiş rol ({rid})"
        return "—"

    name_style = "Real / görünən ad" if cfg.get("use_real_name") else "İstifadəçi adı (@handle)"

    embed = discord.Embed(title="⚙️  Bot Tənzimləmələri", color=discord.Color.blurple())
    embed.add_field(name="📥 Qatılma kanalı",  value=ch("join_channel_id"),  inline=True)
    embed.add_field(name="📤 Ayrılma kanalı",  value=ch("leave_channel_id"), inline=True)
    embed.add_field(name="🏷️ Ad növü",         value=name_style,             inline=True)
    embed.add_field(name="🎭 Qatılma rolu",    value=rl("join_role_id"),     inline=True)
    embed.add_field(name="🤖 Bot rolu",        value=rl("bot_role_id"),      inline=True)

    await interaction.response.send_message(embed=embed, ephemeral=True)


# ─── Error handler ────────────────────────────────────────────────────────────
@tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌  Bu əmri istifadə etmək üçün **Administrator** icazəniz olmalıdır.", ephemeral=True
        )
    else:
        await interaction.response.send_message(f"❌  Xəta: {error}", ephemeral=True)


# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        print("❌  DISCORD_TOKEN mühit dəyişəni tapılmadı!")
        print("   Botunuzu işə salmaq üçün aşağıdakını çalışdırın:")
        print("   Windows:  set DISCORD_TOKEN=tokeniniz")
        print("   Linux/Mac: export DISCORD_TOKEN=tokeniniz")
        exit(1)
    bot.run(token)
