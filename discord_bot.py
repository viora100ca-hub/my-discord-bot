import os
from dotenv import load_dotenv
import discord
from discord import FFmpegPCMAudio
from discord.ext import commands
import json
from datetime import datetime
import random
import asyncio
import yt_dlp
from collections import deque

# Load environment variables from .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# Bot intents and instance setup (disable built-in help for custom !help)
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

# Music player state and options
music_queue = deque()
disconnect_timer = None
YDL_OPTIONS = {'format': 'bestaudio/best', 'noplaylist': True, 'default_search': 'auto'}
FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 'options': '-vn'}

# Allowed roles, member data cache, and word filter list
role_list = ["발로", "롤", "Gamer"]
member_list = []
bad_words = [
    "씨발", "시발", "씨팔", "씨바", "씨1발", "씨!발", "씨~발", "씨뱔", "씌발",
    "씝알", "씹알", "씹발", "씨ㅂ", "ㅆㅂ", "ㅅㅂ", "ㅆㅣ발", "ㅅㅣ발",
    "병신", "븅신", "뼝신", "병1신", "병~신", "ㅂㅅ", "ㅂ신", "병ㅅ",
    "지랄", "찌랄", "지1랄", "지~랄", "ㅈㄹ", "ㅈ랄",
    "개새끼", "개새", "개새1끼", "개쌔끼", "걔새끼", "개색기", "개색히", "ㄱㅅㄱ", "ㄱ새끼",
    "존나", "죤나", "존1나", "좆", "졷", "좆같", "좆까", "ㅈㄴ", "ㅈ까",
    "닥쳐", "ㄷㅊ", "꺼져", "ㄲㅈ", "미친", "ㅁㅊ", "미친놈", "미친년",
    "애자", "엠창", "엄창", "느금마", "니엄마", "애미", "애비"
]

daily_money = 10000


def save_members():
    # Save member data to JSON-formatted text file
    with open("member_list.txt", "w", encoding="utf-8") as file:
        json.dump(member_list, file, ensure_ascii=False, indent=2)


@bot.event
async def on_member_join(member):
    # Send welcome DM and add new member entry
    await member.send(f"Welcome to our server, {member.name}!")
    member_list.append({
        "id": member.id,
        "name": member.name,
        "display_name": member.display_name,
        "money": 0,
        "money_date": 0,
    })

    channel = bot.get_channel(1515151779115962452)
    if channel:
        await channel.send(f"{member.name} joined our server.")

    save_members()


@bot.event
async def on_member_remove(member):
    # Announce member departure and remove from member list
    channel = bot.get_channel(1515151779115962452)
    if channel:
        await channel.send(f"{member.name} left our server.")

    for i in range(len(member_list)):
        if member_list[i]["name"] == member.name:
            del member_list[i]
            save_members()
            break


@bot.event
async def on_ready():
    # Load saved members and sync current guild members on startup
    global member_list
    guild = bot.get_guild(1515151778608582767)

    try:
        with open("member_list.txt", "r", encoding="utf-8") as file:
            member_list = json.load(file)
    except FileNotFoundError:
        member_list = []

    if guild:
        for member in guild.members:
            is_exist = any(m["id"] == member.id for m in member_list)
            if not is_exist:
                member_list.append({
                    "id": member.id,
                    "name": member.name,
                    "display_name": member.display_name,
                    "money": 0,
                    "money_date": 0,
                })

    save_members()
    print("Bot is ready.")


@bot.event
async def on_message(message):
    # Filter messages containing blocked words
    if message.author == bot.user:
        return

    content_lower = message.content.lower()
    if any(word in content_lower for word in bad_words):
        await message.delete()
        await message.channel.send(f"{message.author.mention} Please watch your language.")
        return

    await bot.process_commands(message)


# Role management commands
@bot.command(aliases=["ar"])
async def addrole(ctx, user_name: str, role_name: str):
    # Assign an allowed role to a target member
    role = None
    for allowed_role in role_list:
        if role_name == allowed_role:
            role = discord.utils.get(ctx.guild.roles, name=allowed_role)
            break

    if not role:
        await ctx.send("Role is not allowed or does not exist.")
        return

    member_id = None
    for entry in member_list:
        if user_name == entry["display_name"]:
            member_id = entry["id"]
            break

    if member_id:
        target_member = ctx.guild.get_member(member_id)
        if target_member:
            try:
                await target_member.add_roles(role)
                await ctx.send(f"Assigned {role.name} to {target_member.mention}.")
            except discord.Forbidden:
                await ctx.send("I do not have permission to assign this role.")
        else:
            await ctx.send("User is not currently in the server.")
    else:
        await ctx.send(f"Could not find '{user_name}' in the member list.")


@bot.command(aliases=["rr"])
async def removerole(ctx, user_name: str, role_name: str):
    # Remove an allowed role from a target member
    role = None
    for allowed_role in role_list:
        if role_name == allowed_role:
            role = discord.utils.get(ctx.guild.roles, name=allowed_role)
            break

    if not role:
        await ctx.send("Role is not allowed or does not exist.")
        return

    member_id = None
    for entry in member_list:
        if user_name == entry["display_name"]:
            member_id = entry["id"]
            break

    if member_id:
        target_member = ctx.guild.get_member(member_id)
        if target_member:
            try:
                await target_member.remove_roles(role)
                await ctx.send(f"Removed {role.name} from {target_member.mention}.")
            except discord.Forbidden:
                await ctx.send("I do not have permission to remove this role.")
        else:
            await ctx.send("User is not currently in the server.")
    else:
        await ctx.send(f"Could not find '{user_name}' in the member list.")


# Economy and mini-game commands
@bot.command()
async def daily(ctx):
    # Grant daily currency once per day
    current_date = datetime.now().strftime("%Y-%m-%d")
    for entry in member_list:
        if ctx.author.id == entry["id"]:
            if current_date != entry["money_date"]:
                entry["money"] += daily_money
                entry["money_date"] = current_date
                save_members()
                await ctx.send(f"Daily check-in complete! You received {daily_money}.")
            else:
                await ctx.send("You have already claimed your daily check-in today.")
            return


@bot.command(aliases=["bal"])
async def balance(ctx):
    # Show current balance
    for entry in member_list:
        if ctx.author.id == entry["id"]:
            await ctx.send(f"Your current balance is {entry['money']}.")
            return


@bot.command(aliases=["gamble"])
async def cups(ctx, money: int, cup_count: int):
    # Shell game betting mini-game
    betting_member = None
    for entry in member_list:
        if ctx.author.id == entry["id"]:
            betting_member = entry
            break

    if not betting_member:
        await ctx.send("Member record not found.")
        return

    if money <= 0 or money > betting_member["money"]:
        await ctx.send("Invalid bet amount or insufficient balance.")
        return

    if cup_count <= 0:
        await ctx.send("Cup count must be greater than 0.")
        return

    answer = random.randint(1, cup_count)
    await ctx.send(f"Pick a cup from 1 to {cup_count}! (Enter a number)")

    def check(msg):
        return msg.author == ctx.author and msg.channel == ctx.channel and msg.content.isdigit()

    try:
        guess_msg = await bot.wait_for("message", check=check, timeout=15.0)
        user_choice = int(guess_msg.content)
    except asyncio.TimeoutError:
        await ctx.send("Time is up! Game cancelled.")
        return

    if user_choice == answer:
        winnings = money * cup_count
        betting_member["money"] += winnings - money
        save_members()
        await ctx.send(f"Correct! You won {winnings}!")
    else:
        betting_member["money"] -= money
        save_members()
        await ctx.send(f"Wrong! You lost {money}. The answer was {answer}.")
        await ctx.send("Please bet carefully next time.")


# Voice and music playback helpers/commands
def play_next(ctx, voice_client):
    # Play next queued track or schedule idle disconnect
    global disconnect_timer

    if music_queue:
        next_song = music_queue.popleft()
        source = FFmpegPCMAudio(next_song['url'], **FFMPEG_OPTIONS)
        voice_client.play(source, after=lambda e: play_next(ctx, voice_client))
        asyncio.run_coroutine_threadsafe(
            ctx.send(f"Now playing next: **{next_song['title']}**"),
            bot.loop,
        )
    else:
        async def auto_disconnect():
            await asyncio.sleep(180)
            if voice_client.is_connected() and not voice_client.is_playing():
                await voice_client.disconnect()
                await ctx.send("Disconnected from voice channel due to inactivity.")

        disconnect_timer = asyncio.run_coroutine_threadsafe(auto_disconnect(), bot.loop)


@bot.command(aliases=["p"])
async def play(ctx, *, url: str):
    # Join voice channel and stream audio from URL or search query
    global disconnect_timer

    if not ctx.author.voice:
        await ctx.send("Please join a voice channel first.")
        return

    if not ctx.voice_client:
        voice_client = await ctx.author.voice.channel.connect()
    else:
        voice_client = ctx.voice_client

    if disconnect_timer and not disconnect_timer.done():
        disconnect_timer.cancel()

    async with ctx.typing():
        with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
            try:
                info = ydl.extract_info(url, download=False)
                if 'entries' in info:
                    info = info['entries'][0]

                audio_url = info['url']
                title = info.get('title', 'Untitled')
            except Exception as e:
                await ctx.send(f"Failed to load audio: {e}")
                return

    music_queue.append({'title': title, 'url': audio_url})

    if not voice_client.is_playing():
        current_song = music_queue.popleft()
        source = FFmpegPCMAudio(current_song['url'], **FFMPEG_OPTIONS)
        voice_client.play(source, after=lambda e: play_next(ctx, voice_client))
        await ctx.send(f"Now playing: **{current_song['title']}**")
    else:
        await ctx.send(f"Added to queue: **{title}** (Queued: {len(music_queue)})")


@bot.event
async def on_voice_state_update(member, before, after):
    # Disconnect bot if no human members remain in the voice channel
    if member.bot:
        return

    voice_client = member.guild.voice_client
    if voice_client and voice_client.is_connected():
        members_in_channel = [m for m in voice_client.channel.members if not m.bot]
        if len(members_in_channel) == 0:
            await asyncio.sleep(3)
            recheck = [m for m in voice_client.channel.members if not m.bot]
            if len(recheck) == 0:
                music_queue.clear()
                await voice_client.disconnect()


# Help command
@bot.command(aliases=["h"])
async def help(ctx):
    # Display all available commands and their descriptions
    embed = discord.Embed(
        title="Bot Commands",
        description="Prefix: `!` — Type a command to use it.",
        color=discord.Color.blurple(),
    )

    embed.add_field(
        name="Role Management",
        value=(
            "`!addrole <user> <role>` (`!ar`) - Assign an allowed role to a user\n"
            "`!removerole <user> <role>` (`!rr`) - Remove an allowed role from a user"
        ),
        inline=False,
    )

    embed.add_field(
        name="Economy & Mini-Games",
        value=(
            "`!daily` - Claim your daily currency reward\n"
            "`!balance` (`!bal`) - Check your current balance\n"
            "`!cups <amount> <cups>` (`!gamble`) - Guess the right cup to win money"
        ),
        inline=False,
    )

    embed.add_field(
        name="Music",
        value=(
            "`!play <url or search>` (`!p`) - Play audio or add it to the queue"
        ),
        inline=False,
    )

    embed.add_field(
        name="Utility",
        value=(
            "`!help` (`!h`) - Show this command list"
        ),
        inline=False,
    )

    await ctx.send(embed=embed)


if TOKEN:
    bot.run(TOKEN)
else:
    print("DISCORD_TOKEN not found. Please check your .env file.")