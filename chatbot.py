import os
import sqlite3

from dotenv import load_dotenv
from groq import Groq


# Load API key
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


# -----------------------------
# DATABASE FUNCTIONS
# -----------------------------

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
    SELECT name, brand, price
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


# -----------------------------
# GROQ FUNCTION
# -----------------------------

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

If the user asks about one specific phone, return:

product|field


Possible fields are:

price
color
ram
storage
battery
camera
stock
description


If the user does not mention the phone but refers to the
previously discussed phone using words like:

it
its
that phone
what about the color
what about RAM
what about storage
what about battery
what about camera
is it available

then use the previously discussed product.


Examples:

User:
What phones do you have?

Output:
LIST_ALL


User:
Show me all mobiles

Output:
LIST_ALL


User:
What is the price of Pixel 8?

Output:
Google Pixel 8|price


User:
How much RAM does OnePlus 12 have?

Output:
OnePlus 12|ram


User:
What color is it?

Previously discussed product:
Google Pixel 8

Output:
Google Pixel 8|color


User:
Is it available?

Previously discussed product:
Apple iPhone 15

Output:
Apple iPhone 15|stock


Important rules:

Return ONLY the required output.

Do not explain anything.

Do not add extra sentences.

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


# -----------------------------
# CHATBOT START
# -----------------------------

print("\nMobile Product Chatbot")
print("----------------------")
print("Ask questions about mobile phones.")
print("Type 'exit' to stop.\n")


last_product = None

chat_history = []


while True:

    question = input("You: ")

    if question.lower().strip() == "exit":
        print("Bot: Goodbye!")
        break

    try:

        # Send question to Groq
        result = understand_question(
            question,
            last_product
        )

        print("Groq understood:", result)


        # -----------------------------
        # LIST ALL PRODUCTS
        # -----------------------------

        if result == "LIST_ALL":

            products = get_all_products()

            answer = "\nThese are the mobile phones currently available:\n"

            print("Bot:", answer)

            for i, product in enumerate(products, start=1):

                name = product[0]
                brand = product[1]
                price = product[2]

                print(
                    f"{i}. {name} - "
                    f"{brand} - "
                    f"Rs. {price:,}"
                )

            chat_history.append(
                {
                    "user": question,
                    "bot": "Displayed all available phones."
                }
            )

            print()

            continue


        # -----------------------------
        # CHECK FORMAT
        # -----------------------------

        if "|" not in result:

            print(
                "Bot: Sorry, I could not understand your question."
            )

            print()

            continue


        # Split Groq response
        product_name, field = result.split("|", 1)

        product_name = product_name.strip()
        field = field.strip().lower()


        # Search SQLite
        database_result = search_database(
            product_name,
            field
        )


        # -----------------------------
        # PRODUCT FOUND
        # -----------------------------

        if database_result:

            last_product = product_name

            name = database_result[0]
            value = database_result[1]


            if field == "price":

                answer = (
                    f"The price of {name} "
                    f"is Rs. {value:,}."
                )


            elif field == "stock":

                if value > 0:

                    answer = (
                        f"Yes, {name} is available. "
                        f"We currently have {value} units in stock."
                    )

                else:

                    answer = (
                        f"Sorry, {name} is currently out of stock."
                    )


            elif field == "ram":

                answer = (
                    f"{name} has {value} RAM."
                )


            elif field == "storage":

                answer = (
                    f"{name} has {value} storage."
                )


            elif field == "battery":

                answer = (
                    f"{name} has a {value} battery."
                )


            elif field == "camera":

                answer = (
                    f"{name} has a {value} camera."
                )


            elif field == "color":

                answer = (
                    f"The color of {name} is {value}."
                )


            elif field == "description":

                answer = (
                    f"{name}: {value}"
                )


            else:

                answer = (
                    f"The {field} of {name} is {value}."
                )


            print("Bot:", answer)


            chat_history.append(
                {
                    "user": question,
                    "bot": answer
                }
            )


        # -----------------------------
        # PRODUCT NOT FOUND
        # -----------------------------

        else:

            print(
                "Bot: Sorry, I could not find that information "
                "in the product database."
            )


    except Exception as e:

        print(
            "Bot: Sorry, something went wrong."
        )

        print(
            "Error:",
            e
        )


    print()