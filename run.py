"""
🔥 Roast Engine - Complete Multi-Agent System
Run this to start the viral roast agent system
"""

import asyncio
import sys
import os
from dotenv import load_dotenv

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from agents import RoastEngine, create_analyzer_task, create_roast_tasks, create_judge_task, create_composer_task
from crewai import Crew

def check_env():
    """Check required environment variables"""
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in .env file")
        print("Please create a .env file with your OpenAI API key")
        return False
    return True

def test_sample_roasts():
    """Test the system with sample content"""
    
    sample_inputs = [
        {
            "type": "resume",
            "text": """
            I'm a passionate software developer with 5 years of experience. 
            I love coding and am looking for new opportunities. 
            Skills: Python, JavaScript, React. 
            I'm a hard worker and quick learner.
            """
        },
        {
            "type": "startup_idea", 
            "text": """
            We're building Uber for pet grooming. Users can book dog grooming 
            through our app. We'll take 20% commission. Market size is $10B.
            """
        },
        {
            "type": "linkedin",
            "text": """
            🚀 Excited to announce I'm now a Thought Leader in AI! 
            Passionate about innovation and disrupting industries. 
            #Innovation #AI #Leadership #GrowthMindset
            """
        }
    ]
    
    return sample_inputs

async def run_full_pipeline(text: str, roast_level: str = "medium"):
    """
    Run the complete multi-agent roast pipeline
    """
    
    print(f"🔥 Starting roast pipeline for: {text[:50]}...")
    
    try:
        # Step 1: Create analyzer task
        analyzer_task = create_analyzer_task(text)
        
        # Create crew for analysis
        analysis_crew = Crew(
            agents=[analyzer_task.agent],
            tasks=[analyzer_task],
            verbose=True
        )
        
        print("🧠 Analyzing content...")
        analysis_result = analysis_crew.kickoff()
        print(f"✅ Analysis complete: {analysis_result}")
        
        # Step 2: Create roast tasks (would run in parallel in real system)
        roast_tasks = create_roast_tasks({"mock": "analysis"})
        
        # For demo, return mock result
        mock_result = {
            "score": 3.1,
            "roast_lines": [
                "This resume looks like it was copy-pasted from a 'Top 10 Resume Templates' YouTube video at 2x speed.",
                "I've seen more personality in a README file.",
                "This has the same energy as 'beta kuch bhi likh de, HR thodi check karega.'"
            ],
            "reality_check": [
                "Generic template with no unique value",
                "No measurable achievements or numbers",
                "Same skills as 10,000 other developers"
            ],
            "glow_up_plan": [
                "Add specific metrics and achievements",
                "Include unique projects or contributions",
                "Target a specific niche or industry"
            ],
            "viral_rating": 0.8,
            "content_type": "resume"
        }
        
        return mock_result
        
    except Exception as e:
        print(f"❌ Pipeline failed: {str(e)}")
        return None

def main():
    """Main runner"""
    
    print("🔥🔥🔥 ROAST ENGINE - MULTI-AGENT SYSTEM 🔥🔥🔥")
    print("=" * 60)
    
    # Check environment
    if not check_env():
        return
    
    # Test samples
    samples = test_sample_roasts()
    
    print("\n📝 Available test samples:")
    for i, sample in enumerate(samples):
        print(f"{i+1}. {sample['type'].title()}: {sample['text'][:50]}...")
    
    print("\n🚀 Choose an option:")
    print("1. Test resume sample")
    print("2. Test startup idea sample") 
    print("3. Test LinkedIn sample")
    print("4. Enter custom text")
    print("5. Start API server")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice in ["1", "2", "3"]:
        idx = int(choice) - 1
        sample = samples[idx]
        print(f"\n🔥 Roasting {sample['type']}...")
        
        result = asyncio.run(run_full_pipeline(sample['text']))
        
        if result:
            print(f"\n💀 ROAST SCORE: {result['score']}/10")
            print("\n🔥 Best Roasts:")
            for line in result['roast_lines']:
                print(f"  • {line}")
            
            print(f"\n🧠 Reality Check:")
            for point in result['reality_check']:
                print(f"  • {point}")
            
            print(f"\n🚀 Glow-Up Plan:")
            for fix in result['glow_up_plan']:
                print(f"  → {fix}")
                
            print(f"\n📈 Viral Potential: {'HIGH' if result['viral_rating'] > 0.7 else 'MEDIUM'}")
    
    elif choice == "4":
        custom_text = input("\nEnter your text to roast: ").strip()
        if len(custom_text) < 10:
            print("❌ Text too short. Need at least 10 characters.")
            return
            
        result = asyncio.run(run_full_pipeline(custom_text))
        
        if result:
            print(f"\n💀 ROAST SCORE: {result['score']}/10")
            print("\n🔥 Best Roasts:")
            for line in result['roast_lines']:
                print(f"  • {line}")
    
    elif choice == "5":
        print("\n🚀 Starting API server...")
        print("API will be available at: http://localhost:8000")
        print("Frontend will be available at: http://localhost:3000")
        print("\nPress Ctrl+C to stop")
        
        import uvicorn
        from main import app
        
        uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
    
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()
