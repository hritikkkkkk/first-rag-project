import io
import os
import re
from typing import List, Dict

import numpy as np
import requests
import streamlit as st
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

st.set_page_config(page_title="Ask your files", page_icon="📚", layout="centered")

if "chunks" not in st.session_state:
    st.session_state.chunks = []
if "messages" not in st.session_state:
    st.session_state.messages = []


def split_text(text: str, size: int = 900, overlap: int = 150) -> List[str]:
    text = re.sub(r"\s+", " ", text).strip()
    return [text[i:i + size] for i in range(0, len(text), size - overlap) if text[i:i + size].strip()]


def read_upload(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    data = uploaded_file.getvalue()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        from docx import Document
        return "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
    return data.decode("utf-8", errors="ignore")


def read_url(url: str) -> str:
    response = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)


def embed(texts: List[str], client: OpenAI) -> np.ndarray:
    result = client.embeddings.create(model="text-embedding-3-small", input=texts)
    return np.array([item.embedding for item in result.data], dtype=np.float32)


def answer(question: str, client: OpenAI) -> str:
    chunks = st.session_state.chunks
    vectors = embed([c["text"] for c in chunks], client)
    query_vector = embed([question], client)[0]
    scores = vectors @ query_vector / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(query_vector) + 1e-8)
    top = np.argsort(scores)[-5:][::-1]
    context = "\n\n".join(f"[Source: {chunks[i]['source']}] {chunks[i]['text']}" for i in top)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        messages=[
            {"role": "system", "content": "Answer only from the supplied context. If the answer is not present, say you don't know. Mention source names when useful."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return response.choices[0].message.content


st.title("📚 Ask your file or webpage")
st.caption("Upload a document or paste a web link, then ask anything about it.")

api_key = st.sidebar.text_input("OpenAI API key", value=os.getenv("OPENAI_API_KEY", ""), type="password")
uploaded = st.file_uploader("Drop your file here", type=["pdf", "txt", "md", "docx"])
url = st.text_input("Or paste a webpage link")

if st.button("Add to knowledge base", type="primary"):
    if not api_key:
        st.error("Please add your OpenAI API key in the sidebar.")
    else:
        try:
            text = read_upload(uploaded) if uploaded else read_url(url)
            if not text.strip():
                st.warning("No readable text found.")
            else:
                source = uploaded.name if uploaded else url
                st.session_state.chunks = [{"text": part, "source": source} for part in split_text(text)]
                st.session_state.messages = []
                st.success(f"Added {len(st.session_state.chunks)} text sections from {source}")
        except Exception as exc:
            st.error(f"Could not read this source: {exc}")

if st.session_state.chunks:
    st.divider()
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    question = st.chat_input("Ask a question about your content...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Finding the answer..."):
                try:
                    response = answer(question, OpenAI(api_key=api_key))
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as exc:
                    st.error(f"Answer generate nahi ho saka: {exc}")
else:
    st.info("Start by uploading a file or adding a webpage link above.")
