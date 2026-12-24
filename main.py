
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
from datetime import datetime, timezone
from urllib.parse import urlparse
import os
import json

# ==========================================
# CONFIGURAÇÕES
# ==========================================

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("GUILD_ID")

CANAL_DIVULGAR_PROJETOS = 1585690819459948737
CANAL_PROCURAR_EQUIPE = 1585690869955043338

ARQUIVO_PROJETOS = "projetos.json"

intents = discord.Intents.default()


# ==========================================
# BOT
# ==========================================

class GuidoBot(commands.Bot):

    async def setup_hook(self):

        if GUILD_ID:
            guild = discord.Object(id=int(GUILD_ID))

            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)

            print("Comandos sincronizados no Blox Emperor!")

        else:
            await self.tree.sync()
            print("Comandos globais sincronizados!")


bot = GuidoBot(
    command_prefix="!",
    intents=intents
)


# ==========================================
# BANCO DE DADOS
# ==========================================

def carregar_projetos():

    if not os.path.exists(ARQUIVO_PROJETOS):
        return []

    try:
        with open(ARQUIVO_PROJETOS, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

            if isinstance(dados, list):
                return dados

            return []

    except (json.JSONDecodeError, OSError):
        print("Erro ao carregar projetos.json")
        return []


def salvar_projetos(projetos):

    with open(ARQUIVO_PROJETOS, "w", encoding="utf-8") as arquivo:
        json.dump(
            projetos,
            arquivo,
            ensure_ascii=False,
            indent=4
        )


# ==========================================
# INICIALIZAÇÃO
# ==========================================

@bot.event
async def on_ready():

    print(f"Guido conectado como {bot.user}!")
    print("Blox Emperor está protegido pelo Guido!")


# ==========================================
# TRATAMENTO DE ERROS
# ==========================================

@bot.tree.error
async def tratar_erro(interaction, error):

    print(f"Erro no comando: {error}")

    mensagem = "❌ Ocorreu um erro ao executar esse comando."

    if isinstance(error, app_commands.MissingPermissions):
        mensagem = "❌ Você não tem permissão para isso."

    if interaction.response.is_done():

        await interaction.followup.send(
            mensagem,
            ephemeral=True
        )

    else:

        await interaction.response.send_message(
            mensagem,
            ephemeral=True
        )


# ==========================================
# PING
# ==========================================

@bot.tree.command(
    name="ping",
    description="Verifica se o Guido está funcionando"
)
async def ping(interaction: discord.Interaction):

    latencia = round(bot.latency * 1000)

    embed = discord.Embed(
        title="🏓 Pong!",
        description="O Guido está funcionando normalmente!",
        color=discord.Color.green()
    )

    embed.add_field(
        name="📡 Latência",
        value=f"{latencia} ms"
    )

    await interaction.response.send_message(embed=embed)


# ==========================================
# AJUDA
# ==========================================

@bot.tree.command(
    name="ajuda",
    description="Mostra todos os comandos do Guido"
)
async def ajuda(interaction: discord.Interaction):

    embed = discord.Embed(
        title="🤖 Central de Ajuda — Guido",
        description="Salve, criador! Confira meus comandos:",
        color=discord.Color.blurple()
    )

    embed.add_field(
        name="⚙️ Gerais",
        value=(
            "`/ping` — Verificar funcionamento\n"
            "`/ajuda` — Lista de comandos\n"
            "`/sobre` — Conhecer o Blox Emperor"
        ),
        inline=False
    )

    embed.add_field(
        name="🛠️ Projetos",
        value=(
            "`/publicar_projeto` — Divulgar um projeto\n"
            "`/projetos` — Ver projetos publicados\n"
            "`/procurar_equipe` — Encontrar colaboradores"
        ),
        inline=False
    )

    embed.add_field(
        name="👤 Comunidade",
        value="`/perfil` — Consultar perfil",
        inline=False
    )

    embed.set_footer(
        text="Blox Emperor • Grandes ideias merecem grandes equipes."
    )

    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )


# ==========================================
# SOBRE
# ==========================================

@bot.tree.command(
    name="sobre",
    description="Conheça o Blox Emperor"
)
async def sobre(interaction: discord.Interaction):

    embed = discord.Embed(
        title="👑 Blox Emperor",
        description="Mais do que uma comunidade, uma união de criadores.",
        color=discord.Color.gold()
    )

    embed.add_field(
        name="⚒️ Nossa missão",
        value="Ajudar desenvolvedores Roblox a transformar ideias em projetos reais.",
        inline=False
    )

    embed.add_field(
        name="🤝 Nossa comunidade",
        value="Conversar, compartilhar conhecimentos e encontrar colaboradores.",
        inline=False
    )

    embed.add_field(
        name="💡 Nossa filosofia",
        value="Grandes ideias merecem grandes equipes.",
        inline=False
    )

    embed.set_footer(
        text="Blox Emperor • Construindo juntos."
    )

    await interaction.response.send_message(embed=embed)


# ==========================================
# PUBLICAR PROJETO
# ==========================================

@bot.tree.command(
    name="publicar_projeto",
    description="Divulga seu projeto Roblox na comunidade"
)
@app_commands.describe(
    nome="Nome do projeto",
    descricao="Explique sua ideia",
    link="Link do jogo ou grupo (opcional)"
)
async def publicar_projeto(
    interaction: discord.Interaction,
    nome: str,
    descricao: str,
    link: str = None
):

    if len(nome) > 100 or len(descricao) > 1000:

        await interaction.response.send_message(
            "❌ O nome ou a descrição ultrapassou o limite.",
            ephemeral=True
        )
        return

    if link:

        endereco = urlparse(link)

        if endereco.scheme not in ("http", "https") or not endereco.netloc:

            await interaction.response.send_message(
                "❌ Envie um link válido.",
                ephemeral=True
            )
            return

    await interaction.response.defer(ephemeral=True)

    projetos = carregar_projetos()

    projeto = {
        "nome": nome,
        "descricao": descricao,
        "link": link,
        "criador": interaction.user.id,
        "autor": interaction.user.display_name,
        "data": datetime.now(timezone.utc).isoformat()
    }

    projetos.append(projeto)
    salvar_projetos(projetos)

    embed = discord.Embed(
        title=f"🎮 {nome}",
        description=descricao,
        color=discord.Color.blurple()
    )

    embed.add_field(
        name="👤 Criador",
        value=interaction.user.mention,
        inline=True
    )

    if link:
        embed.add_field(
            name="🔗 Projeto",
            value=f"[Acessar projeto]({link})",
            inline=False
        )

    embed.set_footer(
        text="Blox Emperor • Divulgação de projetos"
    )

    try:

        canal = bot.get_channel(CANAL_DIVULGAR_PROJETOS)

        if canal is None:
            canal = await bot.fetch_channel(CANAL_DIVULGAR_PROJETOS)

        await canal.send(
            embed=embed,
            allowed_mentions=discord.AllowedMentions.none()
        )

        await interaction.followup.send(
            "✅ Seu projeto foi publicado no canal de divulgação!",
            ephemeral=True
        )

    except discord.Forbidden:

        await interaction.followup.send(
            "❌ Não tenho permissão para enviar mensagens naquele canal.",
            ephemeral=True
        )

    except discord.HTTPException:

        await interaction.followup.send(
            "❌ Não consegui publicar seu projeto.",
            ephemeral=True
        )


# ==========================================
# LISTAR PROJETOS
# ==========================================

@bot.tree.command(
    name="projetos",
    description="Mostra os projetos divulgados na comunidade"
)
async def projetos(interaction: discord.Interaction):

    lista = carregar_projetos()

    if not lista:

        await interaction.response.send_message(
            "📭 Ainda não temos projetos publicados!"
        )
        return

    embed = discord.Embed(
        title="🎮 Projetos da Comunidade",
        description="Confira as criações dos nossos membros:",
        color=discord.Color.blurple()
    )

    for projeto in reversed(lista[-5:]):

        valor = (
            f"**Criador:** {projeto.get('autor', 'Desconhecido')}\n"
            f"{projeto.get('descricao', 'Sem descrição')}"
        )

        link = projeto.get("link")

        if link:
            valor += f"\n[🔗 Acessar projeto]({link})"

        embed.add_field(
            name=f"🎮 {projeto.get('nome', 'Projeto sem nome')}"[:256],
            value=valor[:1024],
            inline=False
        )

    embed.set_footer(
        text=f"Total de projetos: {len(lista)}"
    )

    await interaction.response.send_message(embed=embed)


# ==========================================
# PROCURAR EQUIPE
# ==========================================

@bot.tree.command(
    name="procurar_equipe",
    description="Procura colaboradores para seu projeto"
)
@app_commands.describe(
    projeto="Nome do projeto",
    funcoes="Quais colaboradores você procura?",
    detalhes="Conte mais sobre o que precisa"
)
async def procurar_equipe(
    interaction: discord.Interaction,
    projeto: str,
    funcoes: str,
    detalhes: str
):

    if (
        len(projeto) > 100
        or len(funcoes) > 500
        or len(detalhes) > 1000
    ):

        await interaction.response.send_message(
            "❌ Algum campo ultrapassou o limite permitido.",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    embed = discord.Embed(
        title="🤝 Procurando colaboradores!",
        description=f"**Projeto:** {projeto}",
        color=discord.Color.green()
    )

    embed.add_field(
        name="🔎 Vagas disponíveis",
        value=funcoes,
        inline=False
    )

    embed.add_field(
        name="📝 Detalhes",
        value=detalhes,
        inline=False
    )

    embed.add_field(
        name="👤 Responsável",
        value=interaction.user.mention,
        inline=False
    )

    embed.set_footer(
        text="Blox Emperor • Grandes ideias merecem grandes equipes."
    )

    try:

        canal = bot.get_channel(CANAL_PROCURAR_EQUIPE)

        if canal is None:
            canal = await bot.fetch_channel(CANAL_PROCURAR_EQUIPE)

        await canal.send(
            embed=embed,
            allowed_mentions=discord.AllowedMentions.none()
        )

        await interaction.followup.send(
            "✅ Seu pedido de colaboradores foi publicado!",
            ephemeral=True
        )

    except discord.Forbidden:

        await interaction.followup.send(
            "❌ Não tenho permissão para enviar mensagens naquele canal.",
            ephemeral=True
        )

    except discord.HTTPException:

        await interaction.followup.send(
            "❌ Não consegui publicar seu pedido.",
            ephemeral=True
        )


# ==========================================
# PERFIL
# ==========================================

@bot.tree.command(
    name="perfil",
    description="Mostra informações do seu perfil"
)
async def perfil(interaction: discord.Interaction):

    membro = interaction.user

    embed = discord.Embed(
        title="👤 Perfil do Criador",
        color=discord.Color.gold()
    )

    embed.set_thumbnail(
        url=membro.display_avatar.url
    )

    embed.add_field(
        name="🏷️ Nome",
        value=membro.display_name,
        inline=True
    )

    embed.add_field(
        name="🆔 ID",
        value=str(membro.id),
        inline=True
    )

    embed.add_field(
        name="📅 Conta criada",
        value=discord.utils.format_dt(
            membro.created_at,
            style="D"
        ),
        inline=False
    )

    if isinstance(membro, discord.Member) and membro.joined_at:

        embed.add_field(
            name="🤝 Entrou no servidor",
            value=discord.utils.format_dt(
                membro.joined_at,
                style="D"
            ),
            inline=False
        )

    embed.set_footer(
        text="Blox Emperor • Perfil do Criador"
    )

    await interaction.response.send_message(embed=embed)


# ==========================================
# INICIAR GUIDO
# ==========================================

if not TOKEN:
    raise RuntimeError(
        "Token não encontrado no arquivo .env!"
    )

bot.run(TOKEN)
