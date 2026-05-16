# 🔭 DataLens AI — Natural Language Data Explorer

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLaMA3-00f5a0?style=flat)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-636efa?style=flat&logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

> Upload any CSV dataset → ask questions in plain English → get AI-generated charts and insights powered by **LLaMA 3 via Groq**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 **NL Querying** | Ask data questions in plain English — LLaMA 3 interprets intent |
| 📊 **Auto Charting** | AI selects the best chart type: bar, line, scatter, histogram, box, heatmap |
| 🔍 **AI Insights** | Context-aware, data-grounded analysis (not generic summaries) |
| 🎨 **Dark UI** | Sleek dark-themed Streamlit interface with custom CSS |
| ⚡ **Fast Inference** | Sub-second responses via Groq's ultra-low-latency API |
| 📋 **Data Preview** | Explore raw data and statistical summary in the app |

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/karansiva14/datalens-ai.git
cd datalens-ai
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your Groq API key
Create a `.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
```
Get your free key at [console.groq.com](https://console.groq.com)

### 4. Run the app
```bash
streamlit run app.py
```

---

## 🗂️ Project Structure

```
datalens-ai/
├── app.py              # Streamlit UI — main entry point
├── data_processor.py   # CSV loading, column classification, stats
├── llm_chain.py        # Groq (LLaMA 3) for NL→chart spec + insights
├── chart_generator.py  # Plotly chart generation (6 types)
├── requirements.txt
└── README.md
```

---

## 🛠️ Tech Stack

- **LLM:** LLaMA 3 70B via [Groq API](https://groq.com)
- **Frontend:** Streamlit (dark-themed with custom CSS)
- **Visualization:** Plotly Express & Graph Objects
- **Data:** Pandas, NumPy
- **Deployment:** Hugging Face Spaces

---

## 📸 Demo

> Upload a sales CSV → ask *"Which month had the highest revenue?"* → DataLens AI generates a bar chart and explains the trend.

---

## ☁️ Deploying on Hugging Face Spaces

1. Create a new Space → select **Streamlit** runtime
2. Upload all project files
3. Add `GROQ_API_KEY` in **Settings → Repository secrets**
4. App auto-deploys in ~2 minutes

---

## 📄 License

MIT — free to use, modify, and distribute.

---

**Built by [Karan S H](https://linkedin.com/in/karan1414)** · [GitHub](https://github.com/karansiva14)
