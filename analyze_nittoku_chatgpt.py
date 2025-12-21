import os
from dotenv import load_dotenv
import openai

load_dotenv()
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

prompt = """
Analyze the human capital metrics of Nittoku Construction (Japanese specialty construction company):

Key Metrics:
- Employees: 1,187 (Revenue: 63.9B yen)
- Revenue per employee: 53.8M yen
- Age distribution: 20s: 19.7%, 30s: 14.7% (young workforce 34.4%)
- Certifications: 648 1st-class, 526 2nd-class civil engineers
- Patents: 764 applications
- Parental leave: 100% for both genders

Calculate and evaluate:
1. Human capital efficiency (revenue/employee vs industry avg)
2. Knowledge intensity ratio (certified staff/total employees)
3. Innovation index (patents per 100 employees)
4. Talent retention score (based on parental leave and age distribution)
5. Human capital ROI estimate

Provide specific numbers and benchmarks for construction industry.
"""

response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": prompt}],
    max_tokens=500
)
print(response.choices[0].message.content)
