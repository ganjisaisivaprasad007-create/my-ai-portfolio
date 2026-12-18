MY AI PORTFOLIO — PROJECT OVERVIEW

1.  PROJECT INTRODUCTION My AI Portfolio is a collection of practical
    Generative AI experiments, natural language processing applications,
    productivity automation tools and an AI-powered procurement
    analytics application. It demonstrates the use of Python, pretrained
    language models and data analytics to solve educational and business
    problems.

2.  PROJECT OBJECTIVES

-   Explore prompt engineering and language model capabilities.
-   Implement sentiment analysis, text generation and tokenization.
-   Automate repetitive reporting, email drafting and presentation
    creation.
-   Build an interactive supplier evaluation dashboard with AI-generated
    insights.

3.  PROJECT MODULES

A. Prompt Engineering Three documented tasks demonstrate structured
prompts for explaining electronics concepts, classifying feedback into
positive, negative or neutral categories, and creating logistics and
trading promotional designs. The documents include screenshots of
ChatGPT and Claude outputs for the explanation and classification tasks,
and two promotional designs.

B. AI Coding and NLP - Sentiment analysis: classifies sample reviews
using the Hugging Face Transformers pipeline and displays confidence
scores. - Text generation: uses GPT-2 to generate text from prompts,
demonstrating deterministic and sampled generation. - Tokenization: uses
tiktoken with cl100k_base to compare token counts and token
representations for English, Tamil and programming code.

C. Productivity Automation - Email generator: creates personalized
student result emails and performance remarks from CSV data using pandas
and conditional logic. It drafts emails rather than sending them. -
Presentation generator: creates PowerPoint slides from structured CSV
data using python-pptx and summarizes presentation durations and word
counts. - Sales report generator: analyzes sales by region and month,
calculates total sales and average order value, generates a text report
and visualizes sales using Matplotlib. These productivity scripts use
conventional Python automation rather than language-model calls.

4.  MAIN PROJECT — AI-POWERED SUPPLIER PERFORMANCE EVALUATOR

Overview: An interactive Streamlit application that evaluates and ranks
suppliers based on purchase order records. It combines deterministic
performance scoring with AI-generated qualitative evaluations to support
procurement decisions.

Core features: - CSV upload and purchase order data inspection. -
Supplier count, order count, average score and total spend metrics. -
Supplier leaderboard and performance comparison charts. - Identification
of the highest-scoring supplier. - AI-generated strengths, weaknesses,
risks and improvement recommendations using the Groq API and
openai/gpt-oss-20b model. - Downloadable supplier performance report in
CSV format.

Scoring methodology: Delivery score = percentage of received orders
delivered on or before the expected date. Quality score = (1 - rejected
units / ordered units) x 100. Cost score = (lowest supplier average unit
price / supplier average unit price) x 100. Overall score = 40% delivery
score + 40% quality score + 20% cost score. Missing receipt dates are
excluded from the delivery-rate calculation; a supplier with no recorded
receipts receives a zero delivery score. The AI receives the calculated
supplier metrics and is instructed not to alter the scores.

Workflow: Purchase order CSV -> data preprocessing -> supplier-level
aggregation -> weighted scoring -> ranking and visualization -> optional
AI evaluation -> CSV report export.

Dataset: The included purchase_orders.csv contains 48 purchase orders
across 8 suppliers, with order identifiers, supplier names, order dates,
expected and received dates, ordered and rejected quantities, and unit
prices.

5.  TECHNOLOGY STACK Programming: Python Application interface:
    Streamlit Data processing: pandas Visualization: Matplotlib and
    Streamlit charts NLP: Hugging Face Transformers, GPT-2, tiktoken AI
    integration: Groq API, openai/gpt-oss-20b Productivity: python-pptx,
    CSV and text file handling Development format: Jupyter notebooks /
    Google Colab Prompt experiments: ChatGPT and Claude

6.  PRACTICAL APPLICATIONS Procurement performance monitoring, supplier
    comparison, business reporting, student communication, presentation
    automation, feedback classification and multilingual tokenization
    experiments.

7.  SKILLS DEMONSTRATED Python programming, prompt engineering, NLP
    fundamentals, data preprocessing, aggregation, weighted scoring,
    dashboard development, API integration, report generation and
    workflow automation.

8.  CURRENT LIMITATIONS AND FUTURE IMPROVEMENTS

-   The app’s default CSV path is data/purchase_orders.csv, but the
    included CSV is alongside app.py. Correct the path or upload the CSV
    manually.
-   The productivity notebooks reference students.csv, slides.csv and
    sales.csv, which are not included in the archive.
-   AI supplier evaluations require a valid Groq API key and network
    access.
-   Supplier scoring uses fixed weights and average unit prices without
    product-category normalization. Future versions could add
    configurable weights, input validation and more comparable cost
    metrics.
-   README and reflection files are effectively empty. Setup
    instructions and project documentation would improve
    reproducibility.
-   This overview is based on inspection of the supplied source files
    and screenshots; the application and notebooks were not executed or
    independently tested.

9.  CONCLUSION My AI Portfolio demonstrates the practical integration of
    Generative AI, NLP, data analytics and Python automation. Its
    flagship Supplier Performance Evaluator illustrates how calculated
    business metrics can be combined with language-model explanations in
    an interactive decision-support application.

SHORT RESUME DESCRIPTION Developed a Python-based AI portfolio featuring
NLP experiments, automated productivity workflows and a Streamlit
supplier performance dashboard. Implemented weighted supplier scoring,
interactive analytics, CSV reporting and Groq-powered qualitative
supplier evaluations.

