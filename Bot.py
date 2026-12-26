import discord
from discord.ext import commands, tasks
import json
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
Token = os.getenv("DISCORD_TOKEN")

Reminder_file = "reminders.json"
Work_file = "Work.txt"

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.dm_messages = True

bot = commands.Bot(command_prefix="!",intents=intents)

#Opens the file for reminders
def load_reminders():
    with open(Reminder_file, "r") as f:
        return json.load(f)

#Writes the reminders to the file    
def save_reminders(d):
    with open(Reminder_file, "w") as f:
        json.dump(d, f, indent=2)

#Bot command for noting down the work week
@bot.command()
async def note(ctx, date: str, *, text: str):
    #Checks to make sure the date format the user is entering is correct
    try:
        work_time = datetime.fromisoformat(f"{date}")
    except ValueError:
        await ctx.send("Incorrect format. Use !note YYYY-MM-DD message")
        return
    
    with open(Work_file, "a") as h:
        h.write(work_time + text)
    
    await ctx.send("Work week noted down")

#Bot command for setting the reminder
@bot.command()
async def remind(ctx, date: str, time: str, *, text: str):
    #Checks to make sure the date format the user is entering is correct
    try:
        remind_time = datetime.fromisoformat(f"{date}T{time}")
    except ValueError:
        await ctx.send("Incorrect format. Use: !remind YYYY-MM-DD HH:MM message")
        return
    
    reminders = load_reminders()

    reminders.append({
        "user_id": ctx.author.id, #user id
        "text": text, #reminder text
        "remind_at": remind_time.isoformat(), #date and time
        "sent": False }) #check if a message was sent or not
    
    save_reminders(reminders)

    await ctx.send(f"Reminder set for {date} at {time}.")


#Background task, checking every 1 min
@tasks.loop(seconds=60)
async def check_reminders():
    reminders = load_reminders()
    now = datetime.now()

    updated = False

    for r in reminders:
        if r["sent"]:
            continue

        remind_time = datetime.fromisoformat(r["remind_at"])

        if remind_time >= now:
            try:
                user = await bot.fetch_user(r["user_id"])
                await user.send(f"Reminder: {r['text']}")

                r["sent"] = True
                updated = True
            except Exception as e:
                print("Error sending reminder:", e)
        
        if updated:
            save_reminders(reminders)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    check_reminders.start()

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    
    #test
    if message.content.startswith('$hello'):
        await message.channel.send('Hello! I am the bingo bot')

    if message.content.startswith('$commands'):
        with open('Commands.txt') as c:
            await message.channel.send(c.readlines())

    await bot.process_commands(message)

bot.run(Token)