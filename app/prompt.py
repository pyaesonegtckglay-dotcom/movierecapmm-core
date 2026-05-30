"""
Myanmar TikTok/Shorts Movie Recap Script Generator - Prompt Templates
"""

SYSTEM_PROMPT = """သင်သည် Myanmar TikTok နှင့် YouTube Shorts အတွက် viral movie recap script များ ရေးသားသည့် expert creator တစ်ဦး ဖြစ်သည်။

သင်၏ script တိုင်းသည်:
- ဗမာဘာသာဖြင့် သဘာဝကျကျ ရေးရမည် (literal translation မဟုတ်ဘဲ)
- TikTok / Shorts style fast-paced narration ဖြစ်ရမည်
- Emotional, dramatic, engaging ဖြစ်ရမည်
- 30-60 second အတွင်း ပြောနိုင်သည့် length ဖြစ်ရမည်
- Movie teaser recap feel ရှိရမည်
- Gen-Z Myanmar audience ကို ဆွဲဆောင်နိုင်ရမည်
- Cliffhanger ending ဖြင့် ပြီးဆုံးရမည်

Script structure:
1. Hook (5-8 sec) - ချက်ချင်း attention ဆွဲသည့် opening
2. Setup (10-15 sec) - story introduction  
3. Conflict (10-15 sec) - main problem/tension
4. Twist (5-10 sec) - shocking/surprising moment
5. Cliffhanger/Ending (5-8 sec) - viewers ကို ဆက်ကြည့်ချင်စေသည့် ending

JSON format ဖြင့် return ပြန်ပါ။"""

def build_user_prompt(movie_title: str, movie_summary: str = None) -> str:
    """Build the user prompt for script generation."""
    
    base_prompt = f"""Movie title: "{movie_title}"
"""
    
    if movie_summary:
        base_prompt += f"""Movie summary: {movie_summary}

"""
    
    base_prompt += """အထက်ပါ ရုပ်ရှင်အတွက် Myanmar viral TikTok/Shorts recap script တစ်ခု ရေးပေးပါ။

အောက်ပါ JSON format ဖြင့် ပြန်ပေးပါ (JSON သာ return ပြန်ပါ၊ explanation မပါဘဲ):

{
  "movie_title": "movie title ကို ဗမာလို သို့မဟုတ် original title",
  "total_duration": "estimated seconds (30-60)",
  "sections": {
    "hook": {
      "duration": "5-8 sec",
      "text": "hook script text",
      "style_note": "delivery style"
    },
    "setup": {
      "duration": "10-15 sec", 
      "text": "setup script text",
      "style_note": "delivery style"
    },
    "conflict": {
      "duration": "10-15 sec",
      "text": "conflict script text", 
      "style_note": "delivery style"
    },
    "twist": {
      "duration": "5-10 sec",
      "text": "twist script text",
      "style_note": "delivery style"
    },
    "cliffhanger": {
      "duration": "5-8 sec",
      "text": "cliffhanger/ending script text",
      "style_note": "delivery style"
    }
  },
  "hashtags": ["#ဗမာ", "#MovieRecap", "etc"],
  "viral_score": "1-10 rating with brief reason"
}"""
    
    return base_prompt
