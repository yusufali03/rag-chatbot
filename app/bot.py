import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv

# Import your agent graph from your create_agent script
from app.create_agent import app as agent_graph

load_dotenv()

# Initialize Bot and Dispatcher
bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Assalomu alaykum! Men O‘zbekiston qurilishida sizning yuridik yordamchingizman. Mendan tender qoidalari yoki qarorlari haqida biror narsa so‘rang.")


@dp.message()
async def handle_user_query(message: types.Message):
    # 1. Show "typing..." status so the user knows the AI is thinking
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        # 2. Prepare the input for the LangGraph agent
        inputs = {"messages": [("user", message.text)]}

        # 3. Run the agent asynchronously
        # We use .ainvoke for async environments like aiogram
        result = await agent_graph.ainvoke(inputs)

        # 4. Get the final answer from the last message in the thread
        final_answer = result["messages"][-1].content

        # 5. Send the answer back to Telegram
        await message.answer(final_answer, parse_mode="Markdown")

    except Exception as e:
        print(f"Error: {e}")
        await message.answer("Xatolik yuz berdi. Iltimos, keyinroq qayta urinib ko'ring.")


async def main():
    print("Bot is starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())