from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from routes import chat  # Assuming chat.py inside routes/
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai 
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI()

# Mount templates directory
templates = Jinja2Templates(directory="templates")

# Include your route
app.include_router(chat.router)

from fastapi.responses import HTMLResponse
@app.get("/", response_class=HTMLResponse)
async def introduction(request: Request):
    return templates.TemplateResponse("introduction.html", {"request": request})
@app.get("/chat", response_class=HTMLResponse)
async def chat_page(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request})
class Query(BaseModel):
    message: str

TAX_GAME_PROMPT = """
You are a tax planning game assistant. Based on the user's query, generate a personalized 10-month tax saving challenge with:

1. Monthly incomes that should not vary if the user gives the amount use that or else use 100000 for professionals and 1000 for students
2. Monthly tax saving options categorized as high, medium, and low saving potential
3. Each option should include: label, amount, emoji, tax section, and calculated tax saving (30% tax rate)

Please respond with ONLY a JSON object in this exact format:
{
  "monthlyIncomes": {
    "1": 80000, "2": 85000, "3": 90000, "4": 82000, "5": 88000,
    "6": 95000, "7": 87000, "8": 92000, "9": 89000, "10": 100000
  },
  "monthlyOptions": {
    "1": {
      "high": [
        {"label": "ELSS Mutual Funds", "amount": 50000, "emoji": "📈", "section": "80C", "taxSaving": 15000}
      ],
      "medium": [
        {"label": "NSC Investment", "amount": 30000, "emoji": "📜", "section": "80C", "taxSaving": 9000}
      ],
      "low": [
        {"label": "EPF Contribution", "amount": 12000, "emoji": "👔", "section": "80C", "taxSaving": 3600}
      ]
    }
  }
}

Make sure:
- All amounts are realistic Indian tax saving options
- Tax savings are calculated at 30% of investment amount
- Include variety of sections like 80C, 80D, 80E, etc.
- Use appropriate emojis for each investment type
- Provide 3 options each for high/medium/low categories per month
- Total 10 months of data
"""

@app.post("/generate-tax-game")
async def generate_tax_game(query: Query):
    
    full_prompt = f"User Query: {query.message}\n\n{TAX_GAME_PROMPT}"
    print(f"🔍 Processing user query: {query.message}")
    
    try:
        # GEMINI API CALL
        api_key = os.getenv("GEMINI_API_KEY")
        print(f"🔑 API Key status: {'Found' if api_key else 'Not found'}")
        
        if not api_key:
            print("⚠️  No API key found - using default data")
            return get_default_tax_game_data()
            
        print("🚀 Calling Gemini API...")
        genai.configure(api_key=api_key)
        
        model = genai.GenerativeModel("gemini-2.5-pro")
        response = model.generate_content(full_prompt)
        
        print(f"📥 Gemini response length: {len(response.text) if response.text else 0}")
        print(f"📄 Response preview: {response.text[:1000] if response.text else 'No text'}...")
        
        # Parse JSON string from Gemini response safely
        import json, re
        json_str = re.search(r"\{.*\}", response.text, re.DOTALL)
        if json_str:
            print("✅ JSON found in response, parsing...")
            game_data = json.loads(json_str.group(0))
            print("🎯 Successfully generated custom game data!")
            return game_data
        else:
            print("⚠️  No JSON found in response - using default data")
            return get_default_tax_game_data()
            
    except Exception as e:
        print(f"❌ Error calling Gemini API: {str(e)}")
        # Return default data if API call fails
        return get_default_tax_game_data()

CHAT_CLASSIFICATION_PROMPT = """
You are a financial assistant that classifies user queries. Analyze the user's message and respond with ONLY a JSON object in this exact format:

{
  "category": "tax" | "investment" | "savings",
  "response": "A helpful response explaining the topic and offering assistance",
  "confidence": 0.8
}

Classification rules:
- "tax": Questions about tax saving, deductions, sections 80C/80D, tax planning, etc.
- "investment": Questions about stocks, mutual funds, SIP, returns, portfolio, etc.  
- "savings": Questions about budgeting, emergency funds, monthly savings goals, etc.

Always provide a helpful response and suggest playing the relevant game for hands-on learning.
"""

@app.post("/chat")
async def chat_with_bot(query: Query):
    full_prompt = f"User Query: {query.message}\n\n{CHAT_CLASSIFICATION_PROMPT}"
    
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return get_default_chat_response(query.message)
            
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(full_prompt)
        
        import json, re
        json_str = re.search(r"\{.*\}", response.text, re.DOTALL)
        if json_str:
            chat_data = json.loads(json_str.group(0))
            return chat_data
        else:
            return get_default_chat_response(query.message)
            
    except Exception as e:
        print(f"❌ Error in chat classification: {str(e)}")
        return get_default_chat_response(query.message)
SAVINGS_GAME_PROMPT = """
You are a savings planning game assistant. Based on the user's query, generate a personalized 10-month savings challenge.

Instructions:

1. Monthly Income:
   - Use the SAME monthly income for all 10 months (no variation).
   - If the user provides a specific income amount, use that exact amount for all months.
   - If the user does not specify, use ₹50000 for professionals and ₹20000 for students.
   - Store this as identical values for all 10 months in "monthlyIncomes".

2. Savings Options:
   - For each of the 10 months, generate three categories: "aggressive", "moderate", and "conservative".
   - Each category should have 3 different savings options.
   - ALL options across ALL categories and ALL months must have the SAME savings amount.
   - This savings amount should be a reasonable percentage of the monthly income (e.g., 10-30% of income).
   - Example: If monthly income is ₹50000, all savings options should be the same amount like ₹15000.

3. Each option must include:
   - "label": name of the savings method (e.g., Fixed Deposit, Emergency Fund)
   - "amount": must be EXACTLY THE SAME across all options and months
   - "emoji": a relevant emoji for the option
   - "category": the category name (aggressive/moderate/conservative)
   - "description": brief description of the savings method

Output Format (JSON only):
{
  "monthlyIncomes": {
    "1": 50000, "2": 50000, "3": 50000, "4": 50000, "5": 50000,
    "6": 50000, "7": 50000, "8": 50000, "9": 50000, "10": 50000
  },
  "monthlyOptions": {
    "1": {
      "aggressive": [
        {"label": "High Growth Investment", "amount": 15000, "emoji": "🚀", "category": "aggressive", "description": "High risk, high return"},
        {"label": "Equity Mutual Funds", "amount": 15000, "emoji": "📈", "category": "aggressive", "description": "Stock market investment"},
        {"label": "Crypto Savings", "amount": 15000, "emoji": "₿", "category": "aggressive", "description": "Digital currency investment"}
      ],
      "moderate": [
        {"label": "Balanced Fund", "amount": 15000, "emoji": "⚖️", "category": "moderate", "description": "Moderate risk investment"},
        {"label": "Recurring Deposit", "amount": 15000, "emoji": "🏦", "category": "moderate", "description": "Safe bank investment"},
        {"label": "Gold Investment", "amount": 15000, "emoji": "🥇", "category": "moderate", "description": "Precious metal savings"}
      ],
      "conservative": [
        {"label": "Fixed Deposit", "amount": 15000, "emoji": "🛡️", "category": "conservative", "description": "Safe guaranteed returns"},
        {"label": "Emergency Fund", "amount": 15000, "emoji": "🚨", "category": "conservative", "description": "Emergency savings"},
        {"label": "PPF Account", "amount": 15000, "emoji": "🏛️", "category": "conservative", "description": "Tax saving scheme"}
      ]
    },
    "2": { ... }, // Same structure for months 2-10
    ...
    "10": { ... }
  }
}

Strict Rules:
- Monthly income must be IDENTICAL across all 10 months.
- Savings amount must be IDENTICAL across ALL options in ALL categories in ALL months.
- Choose a single reasonable savings amount based on the monthly income (typically 20-30% of income).
- Do not vary any amounts. Everything should be consistent.
- Provide complete data for all 10 months with the same structure.
"""

# INVESTMENT_GAME_PROMPT = """
# You are an investment planning game assistant. Based on the user's query, generate a personalized 10-month investment challenge with:

# 1. Monthly investment budgets that doesnot vary if the user gives the amount use that or else use 2000 for students and 10000 for professionals
# 2. For each month, provide three investment options (safe, moderate, risky), and each option should **cost exactly the same as the monthly investment budget**.
#    - Do not split the budget across multiple options.
#    - Each option is a full investment of the entire monthly amount into a single asset.
#    - Ensure that all three options (safe, moderate, risky) have the **same investment amount** (equal to the monthly budget).
# 3. Each option should include: label, amount, emoji, returnRate, and risk level

# Please respond with ONLY a JSON object in this exact format:
# {
#   "monthlyBudgets": {
#     "1": 15000, "2": 12000, "3": 18000, "4": 14000, "5": 16000,
#     "6": 20000, "7": 13000, "8": 17000, "9": 15000, "10": 19000
#   },
#   "monthlyOptions": {
#     "1": {
#       "safe": [
#         {"label": "Fixed Deposit", "amount": 5000, "emoji": "🏦", "returnRate": 0.065, "risk": "low"}
#       ],
#       "moderate": [
#         {"label": "Balanced Funds", "amount": 8000, "emoji": "⚖️", "returnRate": 0.12, "risk": "medium"}
#       ],
#       "risky": [
#         {"label": "Small Cap Funds", "amount": 12000, "emoji": "🚀", "returnRate": 0.18, "risk": "high"}
#       ]
#     }
#   }
# }

# Make realistic investment amounts and returns based on Indian market conditions.
# the monthly investment should be exactly same as the monthly budget which the user provides.
# """
INVESTMENT_GAME_PROMPT = """
You are an investment planning game assistant. Based on the user's query, generate a personalized 10-month investment challenge with FIXED monthly investment amounts.

IMPORTANT: Monthly investment amount should be FIXED (same for all 10 months). If user specifies an amount, use that for ALL months. Otherwise use ₹15000 for professionals and ₹5000 for students.

Please respond with ONLY a JSON object in this exact format:
{
  "monthlyBudgets": {
    "1": 15000, "2": 15000, "3": 15000, "4": 15000, "5": 15000,
    "6": 15000, "7": 15000, "8": 15000, "9": 15000, "10": 15000
  },
  "monthlyOptions": {
    "1": {
      "safe": [
        {"label": "SBI Fixed Deposit", "amount": 15000, "emoji": "🏦", "returnRate": 0.065, "risk": "low"}
      ],
      "moderate": [
        {"label": "HDFC Balanced Fund", "amount": 15000, "emoji": "⚖️", "returnRate": 0.12, "risk": "medium"}
      ],
      "risky": [
        {"label": "Small Cap Fund", "amount": 15000, "emoji": "🚀", "returnRate": 0.18, "risk": "high"}
      ]
    }
  }
}

Keep the monthly budget EXACTLY THE SAME for all 10 months. Generate realistic Indian investment options.
"""




# @app.post("/generate-savings-game")
# async def generate_savings_game(query: Query):
#     full_prompt = f"User Query: {query.message}\n\n{SAVINGS_GAME_PROMPT}"
#     print(f"🔍 Processing savings query: {query.message}")
    
#     try:
#         # GEMINI API CALL
#         api_key = os.getenv("GEMINI_API_KEY")
#         print(f"🔑 API Key status: {'Found' if api_key else 'Not found'}")
        
#         if not api_key:
#             print("⚠️  No API key found - using default savings data")
#             return get_default_savings_game_data()
            
#         print("🚀 Calling Gemini API for savings game...")
#         genai.configure(api_key=api_key)
        
#         model = genai.GenerativeModel("gemini-1.5-flash")
#         response = model.generate_content(full_prompt)
        
#         print(f"📥 Gemini response length: {len(response.text) if response.text else 0}")
#         print(f"📄 Response preview: {response.text[:200] if response.text else 'No text'}...")
        
#         # Parse JSON string from Gemini response safely
#         import json, re
#         json_str = re.search(r"\{.*\}", response.text, re.DOTALL)
#         if json_str:
#             print("✅ JSON found in response, parsing...")
#             game_data = json.loads(json_str.group(0))
#             print("🎯 Successfully generated custom savings game data!")
#             return game_data
#         else:
#             print("⚠️  No JSON found in response - using default savings data")
#             return get_default_savings_game_data()
            
#     except Exception as e:
#         print(f"❌ Error generating savings game: {str(e)}")
#         return get_default_savings_game_data()

# @app.post("/generate-savings-game")
# async def generate_savings_game(query: Query):
#     full_prompt = f"User Query: {query.message}\n\n{SAVINGS_GAME_PROMPT}"
#     print(f"🔍 Processing savings query: {query.message}")

#     try:
#         api_key = os.getenv("GEMINI_API_KEY")
#         if not api_key:
#             print("⚠️ No API key found - using default savings data")
#             return get_default_savings_data()

#         genai.configure(api_key=api_key)
#         model = genai.GenerativeModel("gemini-1.5-flash")
#         response = model.generate_content(full_prompt)

#         import json, re
#         json_str = re.search(r"\{.*\}", response.text, re.DOTALL)
#         if json_str:
#             game_data = json.loads(json_str.group(0))
#             print("🎯 Custom savings game generated!")
#             return game_data
#         else:
#             print("⚠️ No JSON found - using default")
#             return get_default_savings_data()

#     except Exception as e:
#         print(f"❌ Error: {e}")
#         return get_default_savings_data()

# def get_default_savings_data():
#     return {
#         "monthlyIncomes": {
#             "1": 5000, "2": 6000, "3": 5500, "4": 5800, "5": 6200,
#             "6": 5900, "7": 6100, "8": 6300, "9": 6000, "10": 6500
#         },
#         "monthlyOptions": {
#             "1": {
#                 "aggressive": [{"label": "High Savings", "amount": 2500, "emoji": "💸", "category": "Goal-based", "description": "Save 50%"}],
#                 "moderate": [{"label": "Balanced", "amount": 1500, "emoji": "⚖️", "category": "Balanced", "description": "Save 30%"}],
#                 "conservative": [{"label": "Safe", "amount": 800, "emoji": "🛡️", "category": "Safe", "description": "Save 15%"}]
#             }
#         }
#     }

@app.post("/generate-savings-game")
async def generate_savings_game(query: Query):
    full_prompt = f"User Query: {query.message}\n\n{SAVINGS_GAME_PROMPT}"
    print(f"🔍 Processing savings query: {query.message}")

    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("⚠️ No API key found - using default savings data")
            return get_default_savings_data()

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-pro")
        response = model.generate_content(full_prompt)

        import json, re
        json_str = re.search(r"\{.*\}", response.text, re.DOTALL)
        if json_str:
            game_data = json.loads(json_str.group(0))
            print("🎯 Custom savings game generated!")
            return game_data
        else:
            print("⚠️ No JSON found - using default")
            return get_default_savings_data()

    except Exception as e:
        print(f"❌ Error: {e}")
        return get_default_savings_data()

def get_default_savings_data():
    """Returns properly structured default data matching the frontend expectations"""
    base_options = {
        "aggressive": [
            {"label": "High Savings Rate", "amount": 25000, "emoji": "🎯", "category": "Goal-based", "description": "Save 30% of income"},
            {"label": "Emergency Fund Boost", "amount": 20000, "emoji": "🚨", "category": "Emergency", "description": "Build 6-month expenses"},
            {"label": "Investment Surplus", "amount": 18000, "emoji": "📈", "category": "Investment", "description": "Extra for investments"}
        ],
        "moderate": [
            {"label": "Balanced Approach", "amount": 15000, "emoji": "⚖️", "category": "Balanced", "description": "Save 20% of income"},
            {"label": "Goal-based Savings", "amount": 12000, "emoji": "🎯", "category": "Goals", "description": "For specific targets"},
            {"label": "Systematic Savings", "amount": 10000, "emoji": "📊", "category": "Systematic", "description": "Regular monthly amount"}
        ],
        "conservative": [
            {"label": "Safe Savings", "amount": 8000, "emoji": "🛡️", "category": "Conservative", "description": "Save 10% of income"},
            {"label": "Basic Emergency Fund", "amount": 6000, "emoji": "💰", "category": "Emergency", "description": "Start emergency fund"},
            {"label": "Small Steps", "amount": 4000, "emoji": "👣", "category": "Beginner", "description": "Begin savings habit"}
        ]
    }
    
    # Generate data for all 10 months
    monthly_options = {}
    for i in range(1, 11):
        monthly_options[str(i)] = base_options.copy()
    
    return {
        "monthlyIncomes": {
            "1": 50000, "2": 50000, "3": 50000, "4": 50000, "5": 50000,
            "6": 50000, "7": 50000, "8": 50000, "9": 50000, "10": 50000
        },
        "monthlyOptions": monthly_options
    }




@app.post("/generate-investment-game")
async def generate_investment_game(query: Query):
    full_prompt = f"User Query: {query.message}\n\n{INVESTMENT_GAME_PROMPT}"
    print(f"🔍 Processing investment query: {query.message}")
    
    try:
        # GEMINI API CALL
        api_key = os.getenv("GEMINI_API_KEY")
        print(f"🔑 API Key status: {'Found' if api_key else 'Not found'}")
        
        if not api_key:
            print("⚠️  No API key found - using default investment data")
            return get_default_investment_game_data()
            
        print("🚀 Calling Gemini API for investment game...")
        genai.configure(api_key=api_key)
        
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(full_prompt)
        
        print(f"📥 Gemini response length: {len(response.text) if response.text else 0}")
        print(f"📄 Response preview: {response.text[:200] if response.text else 'No text'}...")
        
        # Parse JSON string from Gemini response safely
        import json, re
        json_str = re.search(r"\{.*\}", response.text, re.DOTALL)
        if json_str:
            print("✅ JSON found in response, parsing...")
            game_data = json.loads(json_str.group(0))
            print("🎯 Successfully generated custom investment game data!")
            return game_data
        else:
            print("⚠️  No JSON found in response - using default investment data")
            return get_default_investment_game_data()
            
    except Exception as e:
        print(f"❌ Error generating investment game: {str(e)}")
        return get_default_investment_game_data()

def get_default_savings_game_data():
    base_options = {
        "aggressive": [
            {"label": "High Savings Rate", "amount": 25000, "emoji": "🎯", "category": "Goal-based", "description": "Save 30% of income"},
            {"label": "Emergency Fund Boost", "amount": 20000, "emoji": "🚨", "category": "Emergency", "description": "Build 6-month expenses"},
            {"label": "Investment Surplus", "amount": 18000, "emoji": "📈", "category": "Investment", "description": "Extra for investments"}
        ],
        "moderate": [
            {"label": "Balanced Approach", "amount": 15000, "emoji": "⚖️", "category": "Balanced", "description": "Save 20% of income"},
            {"label": "Goal-based Savings", "amount": 12000, "emoji": "🎯", "category": "Goals", "description": "For specific targets"},
            {"label": "Systematic Savings", "amount": 10000, "emoji": "📊", "category": "Systematic", "description": "Regular monthly amount"}
        ],
        "conservative": [
            {"label": "Safe Savings", "amount": 8000, "emoji": "🛡️", "category": "Conservative", "description": "Save 10% of income"},
            {"label": "Basic Emergency Fund", "amount": 6000, "emoji": "💰", "category": "Emergency", "description": "Start emergency fund"},
            {"label": "Small Steps", "amount": 4000, "emoji": "👣", "category": "Beginner", "description": "Begin savings habit"}
        ]
    }
    
    monthly_options = {}
    for i in range(1, 11):
        monthly_options[str(i)] = base_options.copy()
    
    return {
        "monthlyIncomes": {
            "1": 80000, "2": 85000, "3": 90000, "4": 82000, "5": 88000,
            "6": 95000, "7": 87000, "8": 92000, "9": 89000, "10": 100000
        },
        "monthlyOptions": monthly_options
    }

def get_default_investment_game_data():
    base_options = {
        "safe": [
            {"label": "Fixed Deposit", "amount": 5000, "emoji": "🏦", "returnRate": 0.065, "risk": "low"},
            {"label": "PPF", "amount": 7000, "emoji": "🛡️", "returnRate": 0.075, "risk": "low"},
            {"label": "NSC", "amount": 6000, "emoji": "📜", "returnRate": 0.068, "risk": "low"}
        ],
        "moderate": [
            {"label": "Balanced Funds", "amount": 8000, "emoji": "⚖️", "returnRate": 0.12, "risk": "medium"},
            {"label": "Hybrid Funds", "amount": 10000, "emoji": "🔄", "returnRate": 0.11, "risk": "medium"},
            {"label": "Debt Funds", "amount": 7000, "emoji": "📋", "returnRate": 0.08, "risk": "medium"}
        ],
        "risky": [
            {"label": "Small Cap Funds", "amount": 12000, "emoji": "🚀", "returnRate": 0.18, "risk": "high"},
            {"label": "Equity Funds", "amount": 15000, "emoji": "📈", "returnRate": 0.15, "risk": "high"},
            {"label": "Sector Funds", "amount": 10000, "emoji": "🏭", "returnRate": 0.20, "risk": "high"}
        ]
    }
    
    monthly_options = {}
    for i in range(1, 11):
        monthly_options[str(i)] = base_options.copy()
    
    return {
        "monthlyBudgets": {
            "1": 15000, "2": 15000, "3": 15000, "4": 15000, "5": 15000,
            "6": 15000, "7": 15000, "8": 15000, "9": 15000, "10": 15000
        },
        "monthlyOptions": monthly_options
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

def get_default_chat_response(message):
    # Simple keyword-based classification as fallback
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["tax", "deduction", "80c", "80d", "section"]):
        return {
            "category": "tax",
            "response": "I can help you with tax planning! Tax saving is important for building wealth. I can suggest various tax-saving instruments like ELSS, PPF, insurance, and more based on your income and goals.",
            "confidence": 0.7
        }
    elif any(word in message_lower for word in ["invest", "stock", "mutual fund", "sip", "portfolio", "returns"]):
        return {
            "category": "investment", 
            "response": "Investment planning is key to wealth creation! I can guide you through different investment options like mutual funds, stocks, bonds, and help you understand risk-return profiles.",
            "confidence": 0.7
        }
    elif any(word in message_lower for word in ["save", "budget", "emergency", "goal", "money"]):
        return {
            "category": "savings",
            "response": "Smart savings habits are the foundation of financial health! I can help you create budgets, set savings goals, and develop strategies to build your emergency fund.",
            "confidence": 0.7
        }
    else:
        return {
            "category": "savings",
            "response": "I'm your financial assistant! I can help with tax planning, investment strategies, and savings goals. What specific area would you like to explore?",
            "confidence": 0.5
        }

def get_default_tax_game_data():
    base_options = {
        "high": [
            {"label": "ELSS Mutual Funds", "amount": 50000, "emoji": "📈", "section": "80C", "taxSaving": 15000},
            {"label": "PPF Investment", "amount": 150000, "emoji": "🛡️", "section": "80C", "taxSaving": 45000},
            {"label": "Life Insurance Premium", "amount": 100000, "emoji": "🏥", "section": "80C", "taxSaving": 30000}
        ],
        "medium": [
            {"label": "NSC Investment", "amount": 30000, "emoji": "📜", "section": "80C", "taxSaving": 9000},
            {"label": "ULIP Premium", "amount": 25000, "emoji": "🔗", "section": "80C", "taxSaving": 7500},
            {"label": "Tax Saver FD", "amount": 20000, "emoji": "🏦", "section": "80C", "taxSaving": 6000}
        ],
        "low": [
            {"label": "EPF Contribution", "amount": 12000, "emoji": "👔", "section": "80C", "taxSaving": 3600},
            {"label": "Home Loan Principal", "amount": 15000, "emoji": "🏠", "section": "80C", "taxSaving": 4500},
            {"label": "Sukanya Samriddhi", "amount": 10000, "emoji": "👧", "section": "80C", "taxSaving": 3000}
        ]
    }
    
    monthly_options = {}
    for i in range(1, 11):
        monthly_options[str(i)] = base_options.copy()
    
    return {
        "monthlyIncomes": {
            "1": 80000, "2": 85000, "3": 90000, "4": 82000, "5": 88000,
            "6": 95000, "7": 87000, "8": 92000, "9": 89000, "10": 100000
        },
        "monthlyOptions": monthly_options
    }