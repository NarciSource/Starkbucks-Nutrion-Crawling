#!/usr/bin/env python
# coding: utf-8

# In[1]:


import json

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


# In[2]:


tools = [
    {
        "type": "function",
        "name": "save_nutrition_info_list",
        "description": "Save nutrition info of a Starbucks Korea menu item.",
        "parameters": {
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "item_name": {"type": "string"},
                            "calories": {"type": "number"},
                            "sugar_g": {"type": "number"},
                            "protein_g": {"type": "number"},
                            "caffeine_mg": {"type": "number"},
                            "sodium_mg": {"type": "number"},
                            "saturated_fat_g": {"type": "number"},
                            "size": {"type": "string"},
                        },
                        "required": ["item_name", "calories"],
                    },
                }
            },
            "required": ["items"],
        },
    },
    {"type": "web_search_preview"},
]


# In[6]:


country = "한국"
sizes = ["숏", "톨", "그란데", "벤티"]
categories = [
    "콜드브루커피",
    "브루드커피",
    "에스프레소",
    "프라푸치노",
    "블렌디드",
    "스타벅스 리프레셔",
    "스타벅스 피지오",
    "티",
    "기타 제조 음료",
    "푸드",
]


# In[7]:


from pprint import pprint


# In[8]:


def get_chat(category, size):
    response = client.responses.create(
        model="gpt-4o-mini",
        input=f"${country} 가장 최신의\
                스타벅스 {category} 메뉴 {size + '사이즈' if size else ''} \
                전체의 영양 성분을 정의된 형식으로 알려줘. \
                결측치는 null로. 출력 형식은 JSON으로. \
                되묻지 말고 정의된 형식으로만 출력해줘.",
        tools=tools,
    )

    pprint(response.output)

    try:
        items = [
            json.loads(rx.arguments)["items"]
            for rx in response.output
            if rx.type == "function_call"
        ]

        return next(iter(items), None)

    except Exception as e:
        print(e)


# In[9]:


targets = []
for category in categories:
    if category == "푸드":
        targets += [(category, None)]
    else:
        targets += [(category, size) for size in sizes]


# In[10]:


nutrition_list = list(zip(targets, map(lambda target: get_chat(*target), targets)))


# In[11]:


import os
import csv

os.makedirs("result", exist_ok=True)

fieldnames = tools[0]["parameters"]["properties"]["items"]["items"]["properties"].keys()

for (category, size), nutrition in filter(lambda d: d[1], nutrition_list):
    print(category, size, nutrition)
    with open(f"result/{category} {size}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(nutrition)


# In[ ]:
