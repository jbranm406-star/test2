import os
import discord
from discord import app_commands
from discord.ext import commands

# إعدادات البوت والـ Intents
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# تحديد أيدي الروم التي ستستقبل الطلبات (قم بتغيير الرقم إلى أيدي الروم الخاصة بك)
LOG_CHANNEL_ID = 1401787408726364211  

# --- تصميم نموذج الطلب (Modal) ---
class ProductOrderModal(discord.ui.Modal, title="طلب منتج 💳"):
    
    # الخانة الأولى: وصف المنتج (Text Input)
    product_description = discord.ui.TextInput(
        label="المنتج اللي تبي تشتريه *",
        style=discord.TextStyle.paragraph,
        placeholder="...اكتب اسم/وصف المنتج اللي تبيـه",
        required=True,
        max_length=500
    )
    
    # الخانة الثانية: نوع المنتج (قائمة خيارات مدمجة داخل النموذج)
    # ملاحظة: المودال في ديسكورد يدعم النصوص، لذا سنطلب منه كتابة الرقم أو الاختيار
    product_type = discord.ui.TextInput(
        label="نوع المنتج (اكتب التصنيف) *",
        style=discord.TextStyle.short,
        placeholder="ديسكورد - ألعاب - حسابات - تصاميم - برمجة",
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        # جلب روم السجلات لإرسال الطلب لها
        channel = interaction.guild.get_channel(LOG_CHANNEL_ID)
        
        if channel:
            # تصميم إمبيد (Embed) محترف لعرض الطلب للإدارة
            embed = discord. those_embed = discord.Embed(
                title="📥 طلب منتج جديد",
                color=discord.Color.purple()
            )
            embed.add_field(name="👤 صاحب الطلب:", value=f"{interaction.user.mention} ({interaction.user.name})", inline=False)
            embed.add_field(name="🗂️ نوع المنتج:", value=self.product_type.value, inline=True)
            embed.add_field(name="📝 الوصف والمواصفات:", value=self.product_description.value, inline=False)
            
            await channel.send(embed=embed)
            await interaction.response.send_message("✅ تم إرسال طلبك بنجاح إلى الإدارة! سيتم التواصل معك قريباً.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ حدث خطأ في إرسال الطلب، يرجى التواصل مع الإدارة مباشرة.", ephemeral=True)

# --- تصميم الزر الذي يفتح النموذج ---
class OrderView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) # timeout=None يجعل الزر يعمل للأبد حتى بعد ريستارت البوت

    @discord.ui.button(label="طلب منتج 🛒", style=discord.ButtonStyle.blurple, custom_id="persistent_order_button")
    async def order_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        # فتح المودال عند الضغط على الزر
        await interaction.response.send_modal(ProductOrderModal())

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name}")
    # تفعيل الزر بشكل دائم ليظل يعمل بعد إعادة تشغيل البوت
    bot.add_view(OrderView())
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(e)

# أمر سلاش (Slash Command) لإرسال رسالة الزر في أي روم تريدها
@bot.tree.command(name="setup_order", description="إعداد رسالة طلب المنتجات")
@app_commands.checks.has_permissions(administrator=True)
async def setup_order(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛒 متجر المنتجات",
        description="إذا كنت ترغب في شراء أحد منتجاتنا (ديسكورد، ألعاب، حسابات، تصاميم، برمجة)، اضغط على الزر أدناه لتعبئة بيانات طلبك.",
        color=discord.Color.gold()
    )
    await interaction.response.send_message("تم إرسال لوحة التحكم بنجاح!", ephemeral=True)
    await interaction.channel.send(embed=embed, view=OrderView())

# تشغيل البوت باستخدام التوكن المخزن في بيئة العمل (نسحبها من Railway)
token = os.getenv("DISCORD_TOKEN")
bot.run(token)
