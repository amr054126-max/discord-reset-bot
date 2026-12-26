import os
import discord
import aiohttp
import asyncio
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

ROOM_NAME = "whm كاسر عينك bye bye 4u #italy🇮🇹✈️"
ROOM_COUNT = 100
ROOM_MESSAGE = "whm كاسر عينك bye bye 4u #italy🇮🇹✈️"


class ResetModal(discord.ui.Modal, title="إعادة تعيين السيرفر"):
    server_name = discord.ui.TextInput(
        label="اسم السيرفر الجديد",
        default=ROOM_NAME
    )
    icon_url = discord.ui.TextInput(
        label="رابط الأفتار (اختياري)",
        required=False,
        placeholder="اتركه فاضي إذا رفعت icon.png بجانب bot.py"
    )
    keep = discord.ui.TextInput(
        label="أسماء رومات لا تُحذف (افصل بفاصلة)",
        required=False,
        placeholder="مثال: قوانين, إعلانات, عام"
    )

    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild

        keep_names = set()
        if self.keep.value.strip():
            keep_names = {x.strip().lower() for x in self.keep.value.split(",") if x.strip()}

        await interaction.response.defer(ephemeral=True)

        icon_bytes = None

        if self.icon_url.value.strip():
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(self.icon_url.value.strip()) as resp:
                        if resp.status == 200:
                            icon_bytes = await resp.read()
            except Exception:
                pass
        else:
            for filename in ("icon.png", "icon.jpg", "icon.jpeg", "icon.webp"):
                if os.path.exists(filename):
                    with open(filename, "rb") as f:
                        icon_bytes = f.read()
                    break

        try:
            new_name = self.server_name.value[:100]
            if icon_bytes:
                await guild.edit(name=new_name, icon=icon_bytes, reason="إعادة تعيين السيرفر")
            else:
                await guild.edit(name=new_name, reason="إعادة تعيين السيرفر")
        except discord.HTTPException:
            pass

        deleted = 0
        for ch in list(guild.channels):
            if isinstance(ch, discord.CategoryChannel):
                continue
            if ch.name.lower() in keep_names:
                continue
            try:
                await ch.delete(reason="إعادة تعيين السيرفر")
                deleted += 1
                await asyncio.sleep(0.8)
            except discord.HTTPException:
                pass

        created = []
        for i in range(1, ROOM_COUNT + 1):
            name = f"{ROOM_NAME}-{i}"
            if len(name) > 100:
                name = name[:100]
            try:
                ch = await guild.create_text_channel(name=name)
                created.append(ch)
                await asyncio.sleep(1.2)

                try:
                    await ch.send(ROOM_MESSAGE)
                    await asyncio.sleep(0.6)
                except discord.HTTPException:
                    pass
            except discord.HTTPException:
                pass

        await interaction.followup.send(
            f"تم تغيير اسم السيرفر والأفتار ✅\nتم حذف {deleted} روم وإنشاء {len(created)} روم ✅",
            ephemeral=True
        )


class ResetView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="إعادة تعيين السيرفر", style=discord.ButtonStyle.danger)
    async def reset_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ResetModal())


@bot.command()
@commands.has_permissions(administrator=True)
async def resetpanel(ctx):
    await ctx.send("⚠️ اضغط الزر لإعادة تعيين السيرفر:", view=ResetView())


bot.run(os.getenv("DISCORD_TOKEN", "TOKEN_BOT_HERE"))