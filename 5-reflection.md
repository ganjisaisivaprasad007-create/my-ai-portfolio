MY AI PORTFOLIO 
 
FIX THESE FIRST
1. API KEY LEAK: 4-ai-mini-project/.env.example has what looks like a real Groq key.
   .gitignore does not cover this file, so it goes to GitHub with your code.
   Delete the key in the Groq console, make a new one, and keep only
   GROQ_API_KEY=your_key_here in the example file. If already pushed, removing
   the line is not enough (it stays in git history), so revoke it.
2. APP DOES NOT START WITH SAMPLE DATA: app.py looks for data/stock_prices.csv,
   but the file is next to app.py. It shows "Sample file not found".
   Fix: create a data folder and move the CSV into it.
3. UNFINISHED TEXT: README.md has TODOs (test summary, improvement, live link).
   test-log.md has TODOs in all 10 test rows and the re-test notes.
   5-reflection.md and the README.MD files in folders 1, 2, 3 are empty.
 
WHAT IS INSIDE
1-prompt-templates (3 Word files, screenshots only)
   Task 1: diode explanation, ChatGPT vs Claude
   Task 2: feedback classification (plain prompt and examples prompt)
   Task 3: two logistics business posters
2-ai-coding (3 notebooks)
   sentiment_ananalysis: sentiment check + GPT-2 text generation
   text: GPT-2 sentence completion
   tokenizer: token counts for English, code and Tamil
3-productivity (3 notebooks)
   email_genrator: result emails from student marks (prints only, does not send)
   presentation_creation: 13-slide PPT from a CSV
   report_generator: sales summary, report.txt and chart
4-ai-mini-project: Stock Price Trend Narrator (Streamlit + pandas + Groq)
   This is the strongest part. pandas does the maths, AI only writes the text.
   It has CSV cleaning, split detection, advice-word blocking, number checking,
   comparison of two stocks and text download.
5-reflection.md: empty
 
TEST RESULTS (after moving the CSV in a copy; your zip is unchanged)
- App loads with no crash. CALM, SPLT, VOLT selections work.
- SPLT 50% drop on 2025-07-03 is detected.
- Number checker catches made-up values like 99.4% and 999.00.
- AI buttons NOT tested (I did not call Groq with your key).
- Notebooks were read, not re-run.
 
OTHER PROBLEMS
- Advice filter misses word forms: "buying", "selling", "recommended",
  "predictions", "holds", "forecasts" all get through. Add these forms.
- stock_prices.csv does not match what generate_data.py produces (all 1040 rows
  differ). Run the script again and commit its output.
- README mentions prompts/prompts.md, but prompts.md is in the project root.
- README.md and README.MD both exist in 4-ai-mini-project. On Windows they
  clash. Delete the empty README.MD.
- students.csv, slides.csv and sales.csv are missing, so folder 3 cannot run.
- Colab links point to other GitHub accounts (shyamganeshdurairaj, Giri-2412).
  Point them to your repo, and if the code came from others, give credit.
- Screenshots show your name and private chat titles. Crop the sidebars.
- Task 3 poster still has [YOUR BUSINESS NAME], phone, email placeholders.
- Prompt tasks have no written comparison. Add 3-4 lines on what you learned.
- In Task 2, the second prompt includes "Here is the text shown on the screen"
  and repeats the first task. Re-run it with only the clean prompt.
- File name typos: sentiment_ananalysis, email_genrator.
- No main README at the top level. Add one listing the 5 folders.
 
ORDER TO FIX
Key -> CSV location -> run the 10 tests and fill the log -> README TODOs and
live link -> reflection -> main README -> screenshots and typos.
 MY AI PORTFOLIO - OVERVIEW (checked 24 Dec 2026)
 
FIX THESE FIRST
1. API KEY LEAK: 4-ai-mini-project/.env.example has what looks like a real Groq key.
   .gitignore does not cover this file, so it goes to GitHub with your code.
   Delete the key in the Groq console, make a new one, and keep only
   GROQ_API_KEY=your_key_here in the example file. If already pushed, removing
   the line is not enough (it stays in git history), so revoke it.
2. APP DOES NOT START WITH SAMPLE DATA: app.py looks for data/stock_prices.csv,
   but the file is next to app.py. It shows "Sample file not found".
   Fix: create a data folder and move the CSV into it.
3. UNFINISHED TEXT: README.md has TODOs (test summary, improvement, live link).
   test-log.md has TODOs in all 10 test rows and the re-test notes.
   5-reflection.md and the README.MD files in folders 1, 2, 3 are empty.
 
WHAT IS INSIDE
1-prompt-templates (3 Word files, screenshots only)
   Task 1: diode explanation, ChatGPT vs Claude
   Task 2: feedback classification (plain prompt and examples prompt)
   Task 3: two logistics business posters
2-ai-coding (3 notebooks)
   sentiment_ananalysis: sentiment check + GPT-2 text generation
   text: GPT-2 sentence completion
   tokenizer: token counts for English, code and Tamil
3-productivity (3 notebooks)
   email_genrator: result emails from student marks (prints only, does not send)
   presentation_creation: 13-slide PPT from a CSV
   report_generator: sales summary, report.txt and chart
4-ai-mini-project: Stock Price Trend Narrator (Streamlit + pandas + Groq)
   This is the strongest part. pandas does the maths, AI only writes the text.
   It has CSV cleaning, split detection, advice-word blocking, number checking,
   comparison of two stocks and text download.
5-reflection.md: empty
 
TEST RESULTS (after moving the CSV in a copy; your zip is unchanged)
- App loads with no crash. CALM, SPLT, VOLT selections work.
- SPLT 50% drop on 2025-07-03 is detected.
- Number checker catches made-up values like 99.4% and 999.00.
- AI buttons NOT tested (I did not call Groq with your key).
- Notebooks were read, not re-run.
 
OTHER PROBLEMS
- Advice filter misses word forms: "buying", "selling", "recommended",
  "predictions", "holds", "forecasts" all get through. Add these forms.
- stock_prices.csv does not match what generate_data.py produces (all 1040 rows
  differ). Run the script again and commit its output.
- README mentions prompts/prompts.md, but prompts.md is in the project root.
- README.md and README.MD both exist in 4-ai-mini-project. On Windows they
  clash. Delete the empty README.MD.
- students.csv, slides.csv and sales.csv are missing, so folder 3 cannot run.
- Colab links point to other GitHub accounts (shyamganeshdurairaj, Giri-2412).
  Point them to your repo, and if the code came from others, give credit.
- Screenshots show your name and private chat titles. Crop the sidebars.
- Task 3 poster still has [YOUR BUSINESS NAME], phone, email placeholders.
- Prompt tasks have no written comparison. Add 3-4 lines on what you learned.
- In Task 2, the second prompt includes "Here is the text shown on the screen"
  and repeats the first task. Re-run it with only the clean prompt.
- File name typos: sentiment_ananalysis, email_genrator.
- No main README at the top level. Add one listing the 5 folders.
 
ORDER TO FIX
Key -> CSV location -> run the 10 tests and fill the log -> README TODOs and
live link -> reflection -> main README -> screenshots and typos.
 
