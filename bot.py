import json
import os
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, CallbackContext

# Get the bot token securely from the environment
bot_token = os.getenv("BOT_TOKEN")

if bot_token is None:
    raise ValueError("Bot token is missing. Please set the BOT_TOKEN in the .env file.")

# Load papers data from JSON file
def load_papers_data():
    try:
        with open('papers.json', 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        print("Error: papers.json file not found.")
        return {}

papers_data = load_papers_data()

async def handle_message(update: Update, context: CallbackContext) -> None:
    message = update.message.text.lower()

    # Check if the message starts with "meta"
    if message.startswith("meta"):
        # Extract the request details
        parts = message.split()
        if len(parts) < 4:
            await update.message.reply_text("⚠️ Please use the format: `meta [year] [subject stream] [past/model]`")
            return

        year = parts[1]
        stream = parts[2].lower()  # Ensure stream is case insensitive
        paper_type = parts[3].lower()

        # Debugging statements
        print("User requested year:", year)
        print("User requested stream:", stream)
        print("Available years in JSON:", papers_data.keys())

        # Check if the year exists in the JSON data
        if year not in papers_data:
            await update.message.reply_text(f"❌ Sorry, we don't have data for the year *{year}*. 😔")
            print(f"Error: Year '{year}' not found in JSON data.")
            return

        print("Available streams for this year:", papers_data[year].keys())

        # Check if the stream exists for the given year
        if stream not in papers_data[year]:
            await update.message.reply_text(f"❌ Sorry, we don't have data for the *{stream}* stream in {year}. 😔")
            print(f"Error: Stream '{stream}' not found for year {year}.")
            return

        # Check if the paper type is valid
        if paper_type not in ["past", "model"]:
            await update.message.reply_text("⚠️ Please specify either 'past' or 'model' for paper type.")
            return

        # Start building the response message
        response = f"*📚 Here are the {paper_type.capitalize()} papers for the {year} {stream} stream:* \n\n"

        for subject, links in papers_data[year][stream].items():
            # Format the paper and marking scheme links as clickable
            paper_link = links.get(paper_type, 'No papers available')
            marking_scheme = links.get('marking_scheme', 'No marking scheme available')

            # Add subject links to the response
            response += f"✨ *{subject.capitalize()}*:\n"
            response += f"  ➡️ [{paper_type.capitalize()} Paper]({paper_link})\n"
            response += f"  ➡️ [Marking Scheme]({marking_scheme})\n\n"

        # Add closing note
        response += "_Good luck with your studies! 📖_"

        # Send the response as a formatted message
        await update.message.reply_text(response, parse_mode='Markdown')

    else:
        await update.message.reply_text("⚠️ Please use the format: `meta [year] [subject stream] [past/model]`")

# Main function to set up the bot
def main():
    if bot_token is None:
        print("Error: BOT_TOKEN is not set. Please provide the token in the .env file.")
        return

    # Create the Application and pass in the bot's token
    application = Application.builder().token(bot_token).build()

    # Handle messages
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Start the bot
    print("🤖 Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()
