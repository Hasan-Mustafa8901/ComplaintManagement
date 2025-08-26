import streamlit as st

st.markdown(
    """
<style>
button {
    height: auto;
    padding-top: 10px !important;
    padding-bottom: 10px !important;
}
</style>
""",
    unsafe_allow_html=True,
)

instructionCol, buttonCol = st.columns([4,1])
with instructionCol:
    with st.expander("Instructions"):
        st.write("Pretend these are the instructions.")
with buttonCol:
    st.button("\nRestart\n", on_click=st.balloons(), use_container_width=True)