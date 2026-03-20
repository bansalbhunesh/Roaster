# 🔥 Roast Engine - Viral AI Agent System

[![GitHub stars](https://img.shields.io/github/stars/bansalbhunesh/Roaster?style=social)](https://github.com/bansalbhunesh/Roaster)
[![GitHub forks](https://img.shields.io/github/forks/bansalbhunesh/Roaster?style=social)](https://github.com/bansalbhunesh/Roaster)
[![GitHub issues](https://img.shields.io/github/issues/bansalbhunesh/Roaster)](https://github.com/bansalbhunesh/Roaster/issues)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

The most brutally honest feedback tool on the internet. Built as a multi-agent system, not a ChatGPT wrapper.

## 🧠 What This Is

- **Multi-agent system**: Analyzer → Roast Agents → Judge → Composer
- **Viral roasting**: Meme references, Shark Tank style, dev humor, desi jokes
- **Actually useful**: Score + insights + improvement plan
- **Shareable**: Generate roast cards that go viral on LinkedIn/WhatsApp

## 🚀 Tech Stack

- **Backend**: Python + FastAPI
- **AI Framework**: CrewAI (multi-agent orchestration)
- **Models**: OpenAI GPT-4 / Claude
- **Frontend**: React + Tailwind
- **Storage**: SQLite (for now)

## 🏗️ Architecture

```
Input → Analyzer Agent → [Meme, Investor, Dev, Desi Agents] → Judge Agent → Composer Agent → Output
```

## 🎯 Agent Roles

1. **Analyzer**: Extracts structure, tone, clarity from input
2. **Meme Agent**: Viral, relatable humor
3. **Investor Agent**: Shark Tank-style feedback  
4. **Dev Agent**: Tech culture roasts
5. **Desi Agent**: Indian context humor
6. **Judge**: Selects best lines, scores output
7. **Composer**: Creates final structured response

## 🛠 Quick Start

```bash
# Clone the repo
git clone https://github.com/bansalbhunesh/Roaster.git
cd Roaster

# Install deps
pip install -r requirements.txt

# Set env
cp .env.example .env
# Edit .env with your OpenAI API key

# Run
python run.py
```

⭐ **If you like this project, please give it a star!**

## 💡 Why This Isn't a Wrapper

- Multiple LLM calls in sequence
- Internal decision-making (judge agent)
- Personality system (different roast styles)
- Structured reasoning pipeline
- Memory and scoring system

## 🔥 Viral Features

- **Roast Levels**: Light 😄 Medium 😬 Savage 💀 Unhinged 🤡
- **Share Cards**: Auto-generate viral images
- **Gamification**: "You're worse than 78% users"
- **Persona Modes**: Different roast styles

## 🎨 Example Output

```
🔥 ROAST SCORE: 3.1/10 💀

"This startup idea feels like 'Uber for X' but even Uber wouldn't invest in this."

🦈 Shark Tank Mode:
"I don't see a business, I see a feature looking for a problem. And for that reason... I'm out."

🧠 Reality Check:
- No clear differentiation
- Weak monetization  
- Generic value prop

🚀 Glow-Up Plan:
→ Target niche X
→ Add Y revenue model
→ Rewrite headline like: "Z"
```

## 📈 Monetization

- Free: 1 roast/day
- ₹99: Unlimited roasts  
- ₹199: Deep Savage Mode

---

## 🤝 Contributing

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing-roast-style`)
3. Commit your changes (`git commit -m 'Add savage roast mode'`)
4. Push to the branch (`git push origin feature/amazing-roast-style`)
5. Open a Pull Request

## 📞 Contact

- **GitHub**: [@bansalbhunesh](https://github.com/bansalbhunesh)
- **Twitter**: [@your_handle] (add your Twitter)

---

⭐ **Built to go viral, not to be generic. If you build something cool with this, give it a star!**
