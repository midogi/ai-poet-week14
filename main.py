import os
import re

import streamlit as st
from langchain_openai import ChatOpenAI
from openai import APIError, AuthenticationError, RateLimitError
from streamlit.errors import StreamlitSecretNotFoundError


st.set_page_config(page_title="인공지능 시인")
st.title("인공지능 시인")

with st.form("poem_form"):
    subject = st.text_input(
        "시의 주제를 입력해주세요.",
        placeholder="예: 비 오는 날의 버스 정류장",
        max_chars=100,
    )
    submitted = st.form_submit_button("시 작성", type="primary")

if submitted:
    subject = subject.strip()
    if not subject:
        st.warning("시의 주제를 입력해주세요.")
        st.stop()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets.get("OPENAI_API_KEY")
        except StreamlitSecretNotFoundError:
            api_key = None

    if not api_key:
        st.error("Streamlit Secrets에 OPENAI_API_KEY를 설정해주세요.")
        st.stop()

    api_key = api_key.strip() if isinstance(api_key, str) else ""
    if re.fullmatch(r"sk-[A-Za-z0-9_-]{20,}", api_key) is None:
        st.error("API 키 형식이 올바르지 않아요. Secrets에 sk-로 시작하는 실제 키를 입력해주세요.")
        st.stop()

    with st.spinner("시 작성 중..."):
        try:
            chat_model = ChatOpenAI(
                model="gpt-4o-mini",
                api_key=api_key,
                max_tokens=450,
                timeout=30,
                max_retries=1,
            )
            result = chat_model.invoke(
                [
                    (
                        "system",
                        "당신은 한국어로 시를 쓰는 시인입니다. "
                        "주제를 바탕으로 제목 한 줄과 시 8~12행만 작성하세요.",
                    ),
                    ("human", f"시의 주제: {subject}"),
                ]
            )
        except AuthenticationError:
            st.error("모델 인증에 실패했어요. Secrets의 API 키를 확인해주세요.")
            st.stop()
        except RateLimitError:
            st.error("모델의 사용량 한도에 도달했어요. 잠시 뒤 다시 시도해주세요.")
            st.stop()
        except APIError:
            st.error("모델에 연결할 수 없어요. 잠시 뒤 다시 시도해주세요.")
            st.stop()

    st.subheader(f"시의 주제 · {subject}")
    st.text(result.content)
