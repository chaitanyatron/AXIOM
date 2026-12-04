
import json
from pathlib import Path
from collections import Counter

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px

from engine.pdf_parser import extract_pdf
from engine.claim_extractor import extract_claims
from engine.embeddings import find_related_claims
from engine.contradiction import analyze_contradictions
from engine.knowledge_graph import build_knowledge_graph

st.set_page_config(
    page_title="AXIOM | Scientific Intelligence",
    page_icon="🔬",
    layout="wide"
)

css = Path("assets/style.css")

if css.exists():
    st.markdown(
        f"<style>{css.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True
    )

if "analysis" not in st.session_state:
    st.session_state.analysis = None

with st.sidebar:
    st.title("AXIOM")
    st.caption("SCIENTIFIC INTELLIGENCE ENGINE")

    st.divider()
    st.subheader("Analysis Configuration")

    threshold = st.slider(
        "Semantic similarity threshold",
        0.20, 0.90, 0.45, 0.05
    )

    max_pairs = st.slider(
        "Maximum comparisons",
        5, 20, 10
    )

    st.divider()

    st.info(
        "Potential contradictions require "
        "human scientific verification."
    )

    if st.button("Reset Analysis"):
        st.session_state.analysis = None
        st.rerun()

st.title("AXIOM")
st.caption(
    "CONTEXT-AWARE SCIENTIFIC "
    "CONTRADICTION DISCOVERY ENGINE"
)

st.divider()
st.subheader("Research Workspace")

def clear_analysis():
    st.session_state.analysis = None

uploaded_files = st.file_uploader(
    "Upload at least two scientific research papers",
    type=["pdf"],
    accept_multiple_files=True,
    on_change=clear_analysis
)

st.caption(
    "Use public research papers only. "
    "Extracted text is sent to the Gemini API."
)

if st.button(
    "INITIATE SCIENTIFIC ANALYSIS",
    disabled=len(uploaded_files) < 2,
    use_container_width=True
):

    st.session_state.analysis = None

    if len(uploaded_files) > 5:
        st.error("Upload a maximum of five papers.")
        st.stop()

    if len({f.name for f in uploaded_files}) != len(uploaded_files):
        st.error("PDF filenames must be unique.")
        st.stop()

    papers = []
    claims = []
    warnings = []

    progress = st.progress(0)
    status = st.empty()

    try:
        for i, file in enumerate(uploaded_files):

            status.info(
                f"Reading paper: {file.name}"
            )

            paper = extract_pdf(file)

            if not paper["full_text"].strip():
                warnings.append(
                    f"No readable text: {file.name}"
                )
                continue

            papers.append(paper)

            status.info(
                f"Extracting scientific claims: {file.name}"
            )

            extracted = extract_claims(paper)

            claims.extend(
                extracted.get("claims", [])
            )

            if extracted.get("input_truncated"):
                warnings.append(
                    f"Paper text truncated: {file.name}"
                )

            progress.progress(
                int((i + 1) / len(uploaded_files) * 50)
            )

        if len(papers) < 2:
            st.error("Two readable PDFs are required.")
            st.stop()

        status.info(
            "Computing semantic relationships..."
        )

        pairs = find_related_claims(
            claims,
            threshold=threshold
        )

        progress.progress(75)

        status.info(
            "Investigating potential contradictions..."
        )

        results = analyze_contradictions(
            pairs,
            max_pairs=max_pairs
        )

        progress.progress(100)

        st.session_state.analysis = {
            "papers": papers,
            "claims": claims,
            "pairs": pairs,
            "results": results,
            "warnings": warnings,
            "threshold": threshold,
            "max_pairs": max_pairs
        }

        status.success("Scientific analysis completed.")

    except Exception as error:
        import traceback
        traceback.print_exc()
        status.error(
            f"Analysis failed: {type(error).__name__}"
        )

        st.warning(
            "Check your API key, model availability, "
            "internet connection and API quota."
        )

analysis = st.session_state.analysis

if analysis is not None:

    papers = analysis["papers"]
    claims = analysis["claims"]
    pairs = analysis["pairs"]
    results = analysis["results"]

    conflicts = [
        r for r in results
        if r["classification"] == "POTENTIAL_CONTRADICTION"
    ]

    verified = sum(
        bool(c.get("evidence_verified"))
        for c in claims
    )

    for warning in analysis["warnings"]:
        st.warning(warning)

    st.divider()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Research Papers", len(papers))
    c2.metric("Scientific Claims", len(claims))
    c3.metric("Potential Conflicts", len(conflicts))
    c4.metric("Verified Quotations", verified)

    st.caption(
        f"Related claim pairs: {len(pairs)} | "
        f"Analyzed comparisons: {len(results)} | "
        f"Threshold: {analysis['threshold']}"
    )

    if not pairs:
        st.warning(
            "No related claims found. Try a lower "
            "similarity threshold or more closely "
            "related research papers."
        )

    elif len(results) < min(
        len(pairs), analysis["max_pairs"]
    ):
        st.warning(
            "Some selected comparisons were not returned."
        )

    st.divider()

    overview, comparison, graph, extracted, export = st.tabs([
        "Overview",
        "Paper Comparisons",
        "Knowledge Graph",
        "Scientific Claims",
        "Export Report"
    ])

    with overview:

        st.subheader("Scientific Relationship Distribution")

        counts = Counter(
            r["classification"] for r in results
        )

        if counts:
            df = pd.DataFrame({
                "Relationship": list(counts.keys()),
                "Count": list(counts.values())
            })

            fig = px.pie(
                df,
                names="Relationship",
                values="Count",
                hole=0.65,
                color="Relationship",
                color_discrete_map={
                    "POTENTIAL_CONTRADICTION": "#F43F5E",
                    "SUPPORTING": "#22C55E",
                    "CONTEXTUAL_DIFFERENCE": "#F59E0B",
                    "INSUFFICIENT_EVIDENCE": "#64748B",
                    "UNRELATED": "#334155"
                }
            )

            fig.update_layout(
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("No classified relationships yet.")

        st.subheader("Analyzed Research Papers")

        for paper in papers:
            with st.expander(paper["title"]):
                st.write("Author:", paper["author"])
                st.write("Pages:", paper["total_pages"])
                st.write("Filename:", paper["filename"])

    with comparison:

        st.subheader("Cross-Paper Scientific Comparisons")

        relationship = st.selectbox(
            "Filter relationships",
            [
                "ALL",
                "POTENTIAL_CONTRADICTION",
                "CONTEXTUAL_DIFFERENCE",
                "SUPPORTING",
                "INSUFFICIENT_EVIDENCE",
                "UNRELATED"
            ]
        )

        filtered = [
            r for r in results
            if relationship == "ALL"
            or r["classification"] == relationship
        ]

        if not filtered:
            st.info("No matching comparisons found.")

        for i, result in enumerate(filtered):

            classification = result["classification"]

            with st.expander(
                f"Comparison {i + 1} — {classification}",
                expanded=(i == 0)
            ):

                if classification == "POTENTIAL_CONTRADICTION":
                    st.error("Potential scientific contradiction")

                elif classification == "SUPPORTING":
                    st.success("Supporting scientific findings")

                elif classification == "CONTEXTUAL_DIFFERENCE":
                    st.warning("Different experimental contexts")

                else:
                    st.info(classification)

                left, right = st.columns(2)

                for column, key, label in [
                    (left, "claim_a", "Paper A"),
                    (right, "claim_b", "Paper B")
                ]:

                    claim = result[key]

                    with column:

                        st.markdown(f"### {label}")
                        st.caption(claim["source"])

                        st.markdown("**Scientific Finding**")
                        st.write(claim["claim"])

                        st.markdown("**Source Evidence**")
                        st.write(
                            claim.get("evidence", "Not reported")
                        )

                        st.caption(
                            f"Page: {claim.get('page', '?')}"
                        )

                        st.write(
                            "Quotation verified:",
                            claim.get("evidence_verified", False)
                        )

                        st.markdown("**Methodology**")
                        st.write(
                            claim.get("methodology", "Not reported")
                        )

                        st.markdown("**Sample Size**")
                        st.write(
                            claim.get("sample_size", "Not reported")
                        )

                        st.markdown("**Experimental Conditions**")
                        st.write(
                            claim.get(
                                "experimental_conditions",
                                "Not reported"
                            )
                        )

                st.divider()

                st.metric(
                    "Semantic Similarity",
                    f"{result['similarity'] * 100:.1f}%"
                )

                st.markdown("### Contextual Explanation")
                st.write(
                    result.get("explanation", "")
                )

                st.markdown("### Methodological Differences")
                st.write(
                    result.get("methodological_difference", "")
                )

                st.markdown("### Potential Research Gap")
                st.write(
                    result.get("research_gap", "")
                )

    with graph:

        st.subheader("Scientific Knowledge Network")

        st.caption(
            "Purple: Papers | Blue: Claims | "
            "Red: Potential conflicts | "
            "Green: Supporting | "
            "Orange: Contextual differences"
        )

        if claims:
            try:
                graph_html = build_knowledge_graph(
                    claims,
                    results
                )

                components.html(
                    graph_html,
                    height=650,
                    scrolling=True
                )

            except Exception:
                st.warning("Knowledge graph could not render.")

        else:
            st.info("No claims available for visualization.")

    with extracted:

        st.subheader("Structured Scientific Claims")

        for i, claim in enumerate(claims):

            with st.expander(
                f"Claim {i + 1}: {claim['claim'][:100]}"
            ):

                for key, value in claim.items():
                    st.markdown(
                        f"**{key.replace('_', ' ').title()}**"
                    )
                    st.write(value)

    with export:

        st.subheader("Export Research Intelligence")

        report = {
            "project": "AXIOM",
            "disclaimer": (
                "AI-generated scientific analysis. "
                "Requires human verification."
            ),
            "papers": [
                {
                    "title": p["title"],
                    "filename": p["filename"],
                    "pages": p["total_pages"]
                }
                for p in papers
            ],
            "settings": {
                "threshold": analysis["threshold"],
                "max_pairs": analysis["max_pairs"]
            },
            "warnings": analysis["warnings"],
            "claims": claims,
            "comparisons": results
        }

        st.download_button(
            "Download Complete JSON Report",
            json.dumps(report, indent=4, ensure_ascii=False),
            file_name="axiom_report.json",
            mime="application/json"
        )

        if claims:
            st.download_button(
                "Download Scientific Claims CSV",
                pd.DataFrame(claims).to_csv(index=False),
                file_name="axiom_claims.csv",
                mime="text/csv"
            )

else:
    st.info(
        "Upload at least two research papers "
        "and initiate scientific analysis."
    )

st.divider()
st.caption(
    "AXIOM v1.0 | Scientific Intelligence Engine"
)
