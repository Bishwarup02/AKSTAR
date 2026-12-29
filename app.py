import streamlit as st
import requests
import os


API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)

st.set_page_config(
    page_title="AKSTAR",
    page_icon="data/logo/akstar-icon.ico",
    layout="wide"
)

left, center, right = st.columns([1, 2, 1])

with center:

    with st.container(horizontal=True, horizontal_alignment="center"):
        logo = st.empty()
        logo.image("data/logo/akstar-logo.png", width=150)

    st.markdown(
        "<h1 style='text-align: center;'>AKSTAR</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <p style='text-align: center; color: #9CA3AF;'>
        AI-powered Knowledge System for Troubleshooting,
        Analysis and Resolution
        </p>
        """,
        unsafe_allow_html=True
    )

st.divider()

with st.form("incident_form"):

    query = st.text_area(
        "Describe your incident",
        placeholder="Paste an error message or application logs...",
        height=180,
        max_chars=5000
    )

    uploaded_file = st.file_uploader(
        "Upload a screenshot (optional)",
        type=["png", "jpg", "jpeg"],
        max_upload_size=5
    )

    submitted = st.form_submit_button(
        "Awaken Akstar",
        type="primary"
    )


def analyze_incident(query, uploaded_file=None):
    

    if uploaded_file is not None:

        response = requests.post(
            f"{API_URL}/analyze-image",

            files={
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type
                )
            },

            data={
                "query": query or "Please diagnose this image"
            },

            timeout=120
        )

    else:

        response = requests.post(
            f"{API_URL}/analyze",

            json={
                "query": query
            },

            timeout=120
        )

    response.raise_for_status()

    return response.json()

def display_result(result):

    st.divider()

    st.header("Incident Analysis")

    # Problem summary
    with st.container(border=True):

        st.subheader("📋 Problem Summary")

        st.text(result["problem_summary"])

    # Insufficient evidence
    if result["insufficient_evidence"]:

        st.warning(
            "Insufficient evidence to establish "
            "a reliable diagnosis."
        )

    else:

        causes = result["possible_causes"]

        steps = result["troubleshooting_steps"]

        sources = set()

        # Overview metrics
        col1, col2, col3 = st.columns(3)

        for item in causes:

            for source in item["source_ids"]:
                sources.add(source)

        for item in steps:

            for source in item["source_ids"]:
                sources.add(source)

        with col1:
            st.metric("Possible Causes", len(causes))

        with col2:
            st.metric("Troubleshooting Steps", len(steps))

        with col3:
            st.metric("Unique Sources", len(sources))

        st.divider()

        # Root causes
        st.subheader("🔍 Possible Root Causes")

        if causes:

            for index, item in enumerate(causes, start=1):

                with st.container(border=True):

                    st.markdown(f"**Possible Cause {index}**")

                    st.text(item["cause"])

                    for source in item["source_ids"]:
                        st.caption(f"📎 Source: {source}")

        else:
            st.info("No specific root cause identified.")

        # Troubleshooting steps
        st.subheader("🛠️ Recommended Troubleshooting")

        if steps:

            for index, item in enumerate(steps, start=1):

                with st.container(border=True):

                    st.markdown(f"**Step {index}**")

                    st.text(item["action"])

                    for source in item["source_ids"]:
                        st.caption(f"📎 Source: {source}")

        else:
            st.info(
                "No specific troubleshooting steps available."
            )

        # Referenced sources
        if sources:

            with st.expander("📚 Referenced Sources"):

                for source in sorted(sources):

                    if source.startswith("INC-"):

                        st.markdown(
                            f"**{source}** — Historical Incident"
                        )

                    elif source.startswith("DOC-"):

                        st.markdown(
                            f"**{source}** — Technical Documentation"
                        )

                    else:
                        st.write(source)

    # Clarification questions
    questions = result["clarification_questions"]

    if questions:

        st.subheader("💬 Additional Information Required")

        with st.container(border=True):

            for index, question in enumerate(
                questions, start=1
            ):
                st.text(f"{index}. {question}")

    st.divider()

    st.caption(
        "AKSTAR provides AI-generated troubleshooting "
        "recommendations. Verify findings before making "
        "production changes."
    )

if submitted:

    st.session_state.pop("result", None)

    query = query.strip()


    if not query and uploaded_file is None:

        st.error("Please provide an error or screenshot.")

    else:

        try:
            logo.image(
                "data/logo/akstar-loading.svg",
                width=150
            )

            with st.spinner("AKSTAR is investigating your incident..."):

                result = analyze_incident(query, uploaded_file)


                st.session_state["result"] = result

        except requests.exceptions.ConnectionError:
            st.error("Unable to connect to AKSTAR backend.")

        except requests.exceptions.Timeout:
            st.error("The investigation timed out.")

        except requests.exceptions.HTTPError as e:
            st.error(f"API error: {e}")

        finally:

            logo.image("data/logo/akstar-logo.png",width=150)

if "result" in st.session_state:

    display_result(st.session_state["result"])