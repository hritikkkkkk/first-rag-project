# Ask your file or webpage

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Enter an OpenAI API key in the sidebar, upload a PDF/TXT/MD/DOCX file or paste a webpage URL, and ask questions in the chat box.
RAG-based document and webpage Q&A app

A web application that lets you ask questions about your own documents or a webpage in plain language. You upload PDF, TXT, Markdown or DOCX files, or paste a link, and the app answers from that content and shows its sources.

It extracts and cleans the text, splits it into overlapping chunks, converts them into OpenAI embeddings and stores them locally in FAISS. For each question, it retrieves the most relevant chunks and passes them to the model. If the answer isn't there, it is instructed to say so.



Key features

Multiple file uploads and webpage links
Chat interface with follow-up questions
Source names under answers, with page numbers for PDFs
Cached embeddings, so unchanged content isn't processed again
Loading indicators and clear error messages

Tech stack: Python, Streamlit, OpenAI API, FAISS, pypdf, python-docx, BeautifulSoup
Cached embeddings, so unchanged content isn't processed again
Loading indicators and clear error messages

Tech stack: Python, Streamlit, OpenAI API, FAISS, pypdf, python-docx, BeautifulSoup
