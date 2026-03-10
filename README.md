# Financial Assistant Agent

A CLI chatbot built with raw Python and OpenAI function calling.

## Features

- Financial Assistant persona
- Mock stock price lookup
- Mock exchange rate lookup
- Parallel tool calls
- Conversation memory
- Error handling

## Setup

1. Create a virtual environment:
   python -m venv venv

2. Activate it:
   - macOS / Linux:
     source venv/bin/activate
   - Windows:
     venv\Scripts\activate

3. Install dependencies:
   pip install -r requirements.txt

4. Create .env file:
   copy .env.example to .env

5. Add your OpenAI API key to .env:
   OPENAI_API_KEY=your_key_here

## Run

python main.py

## Demo prompts

1. Who are you?
2. What is the price of NVDA?
3. Compare the stock prices of AAPL and TSLA.
4. My name is Hsiang Chieh.
5. What is my name?
6. What is the price of GOOG?
7. Check AAPL price and JPY_TWD rate.
