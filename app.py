import os
import sqlite3

import streamlit as st
from dotenv import load_dotenv
from groq import Groq


# -----------------------------------
# SETUP
# -----------------------------------

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)


# -----------------------------------
# DATABASE FUNCTIONS
# -----------------------------------

def get_product_names():

    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM products")

    products = [row[0] for row in cursor.fetchall()]

    conn.close()

    return products


def get_all_products():

    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, brand, price, color, ram, storage, stock
        FROM products
    """)

    products = cursor.fetchall()

    conn.close()

    return products


def search_database(product_name, field):

    allowed_fields = [
        "price",
        "color",
        "ram",
        "storage",
        "battery",
        "camera",
        "stock",
        "description"
    ]

    if field not in allowed_fields:
        return None

    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()

    query = f"""
        SELECT name, {field}
        FROM products
        WHERE name = ?
    """

    cursor.execute(query, (product_name,))

    result = cursor.fetchone()

    conn.close()

    return result


# -----------------------------------
# GROQ
# -----------------------------------

def understand_question(question, last_product=None):

    products = get_product_names()

    product_list = ", ".join(products)

    prompt = f"""
You are a mobile phone product database assistant.

Available products:
{product_list}

Previously discussed product:
{last_product if last_product else "None"}

Understand the user's question.

There are two types of requests.

TYPE 1:

If the user asks to:
- show all phones
- list all phones
- tell all phone names
- show available mobiles
- show all products
- tell what phones are available
- tell what mobiles we have

Return exactly:

LIST_ALL


TYPE 2:

If the user asks about a specific phone, return:

product|field


Possible fields:

price
color
ram
storage
battery
camera
stock
description


If the user refers to the previous phone using words such as:

it
its
that phone
what about the RAM
what about the storage
what color is it
what about the battery
what about its camera
is it available

use the previously discussed product.


Examples:

User: What phones do you have?
Output: LIST_ALL

User: What is the price of Pixel 8?
Output: Google Pixel 8|price

User: What color is it?
Previously discussed product: Google Pixel 8
Output: Google Pixel 8|color

User: Is it available?
Previously discussed product: Apple iPhone 15
Output: Apple iPhone 15|stock


Return ONLY the required output.

Do not explain anything.

User question:
{question}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()


# -----------------------------------
# GENERATE ANSWER
# -----------------------------------

def generate_answer(question):

    last_product = st.session_state.last_product

    result = understand_question(
        question,
        last_product
    )

    # User wants all phones
    if result == "LIST_ALL":

        products = get_all_products()

        answer = "### Available Mobile Phones\n\n"

        for i, product in enumerate(products, start=1):

            name = product[0]
            brand = product[1]
            price = product[2]
            color = product[3]
            ram = product[4]
            storage = product[5]
            stock = product[6]

            answer += (
                f"**{i}. {name}**\n\n"
                f"- Brand: {brand}\n"
                f"- Price: Rs. {price:,}\n"
                f"- Color: {color}\n"
                f"- RAM: {ram}\n"
                f"- Storage: {storage}\n"
                f"- Stock: {stock}\n\n"
            )

        return answer


    # Invalid response from Groq
    if "|" not in result:

        return (
            "Sorry, I could not understand that question. "
            "Please ask about one of the available mobile phones."
        )


    product_name, field = result.split("|", 1)

    product_name = product_name.strip()
    field = field.strip().lower()


    database_result = search_database(
        product_name,
        field
    )


    if not database_result:

        return (
            "Sorry, I could not find that information "
            "in the product database."
        )


    # Remember currently discussed phone
    st.session_state.last_product = product_name

    name = database_result[0]
    value = database_result[1]


    if field == "price":

        return f"The price of **{name}** is **Rs. {value:,}**."


    elif field == "stock":

        if value > 0:

            return (
                f"Yes, **{name}** is available. "
                f"We currently have **{value} units** in stock."
            )

        else:

            return f"Sorry, **{name}** is currently out of stock."


    elif field == "color":

        return f"The color of **{name}** is **{value}**."


    elif field == "ram":

        return f"**{name}** has **{value} RAM**."


    elif field == "storage":

        return f"**{name}** has **{value} storage**."


    elif field == "battery":

        return f"**{name}** has a **{value} battery**."


    elif field == "camera":

        return f"**{name}** has a **{value} camera**."


    elif field == "description":

        return f"**{name}:** {value}"


    return f"The {field} of **{name}** is **{value}**."


# -----------------------------------
# STREAMLIT PAGE
# -----------------------------------

st.set_page_config(
    page_title="Mobile Product Chatbot",
    page_icon="📱",
    layout="centered"
)


st.title("📱 Mobile Product Chatbot")

st.caption(
    "Ask me about mobile prices, colors, RAM, storage, "
    "battery, camera and availability."
)


# -----------------------------------
# SESSION MEMORY
# -----------------------------------

if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! 👋 I'm your mobile product assistant. "
                "Ask me about any available mobile phone."
            )
        }
    ]


if "last_product" not in st.session_state:

    st.session_state.last_product = None


# -----------------------------------
# SIDEBAR
# -----------------------------------

with st.sidebar:

    st.header("📱 Product Assistant")

    st.write("Example questions:")

    st.write("• What phones do you have?")
    st.write("• What is the price of Pixel 8?")
    st.write("• What color is it?")
    st.write("• How much RAM does it have?")
    st.write("• Is iPhone 15 available?")
    st.write("• What is the battery of OnePlus 12?")

    st.divider()

    if st.button("🗑️ Clear Chat"):

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! 👋 I'm your mobile product assistant. "
                    "How can I help you?"
                )
            }
        ]

        st.session_state.last_product = None

        st.rerun()


# -----------------------------------
# DISPLAY CHAT HISTORY
# -----------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# -----------------------------------
# CHAT INPUT
# -----------------------------------

question = st.chat_input(
    "Ask about a mobile phone..."
)


if question:

    # Save user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )

    # Display user message
    with st.chat_message("user"):

        st.markdown(question)


    # Generate bot response
    with st.chat_message("assistant"):

        with st.spinner("Checking product database..."):

            try:

                answer = generate_answer(question)

            except Exception as e:

                answer = (
                    "Sorry, something went wrong while processing "
                    "your request."
                )

                print("Error:", e)

        st.markdown(answer)


    # Save bot response
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )