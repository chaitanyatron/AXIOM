
import streamlit as st
from engine.pdf_parser import extract_pdf

st.set_page_config(
    page_title="AXIOM | Research Intelligence",
    page_icon="🧬",
    layout="wide"
)

st.title("AXIOM")
st.caption("CONTEXT-AWARE SCIENTIFIC INTELLIGENCE ENGINE")

st.divider()

st.subheader("Research Workspace")

uploaded_files = st.file_uploader(
    "Upload scientific research papers",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    papers = []

    for file in uploaded_files:
        try:
            papers.append(extract_pdf(file))
        except Exception as error:
            st.error(f"Could not read {file.name}: {error}")

    col1, col2, col3 = st.columns(3)

    col1.metric("Research Papers", len(papers))

    col2.metric(
        "Pages Analyzed",
        sum(p["total_pages"] for p in papers)
    )

    col3.metric(
        "Words Extracted",
        sum(len(p["full_text"].split()) for p in papers)
    )

    st.divider()

    for paper in papers:
        with st.expander(paper["title"]):
            st.write("Author:", paper["author"])
            st.write("Pages:", paper["total_pages"])

            if not paper["full_text"]:
                st.warning("No readable text found.")
            else:
                st.text_area(
                    "Extracted Research Text",
                    paper["full_text"],
                    height=300,
                    key=paper["filename"]
                )

else:
    st.info("Upload research papers to begin analysis.")

st.divider()
st.caption("AXIOM v0.1 | Research Prototype")


