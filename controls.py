import streamlit as st


def precise_slider(
    label,
    minimum,
    maximum,
    default,
    step=1,
    key=None,
    disabled=False
):

    key = key or label
    slider_key = f"{key}_slider"
    number_key = f"{key}_number"

    saved_key = f"_saved_precise_{key}"
    value = st.session_state.setdefault(saved_key, default)
    st.session_state[slider_key] = value
    st.session_state[number_key] = value

    def update_number():
        st.session_state[saved_key] = st.session_state[slider_key]
        st.session_state[number_key] = (
            st.session_state[slider_key]
        )

    def update_slider():
        st.session_state[saved_key] = st.session_state[number_key]
        st.session_state[slider_key] = (
            st.session_state[number_key]
        )

    st.markdown(f"**{label}**")
    left, right = st.columns([3, 2], vertical_alignment="center")

    with left:

        st.slider(
            label,
            min_value=minimum,
            max_value=maximum,
            step=step,
            key=slider_key,
            disabled=disabled,
            on_change=update_number,
            label_visibility="collapsed"
        )

    with right:

        st.number_input(
            label,
            min_value=minimum,
            max_value=maximum,
            step=step,
            key=number_key,
            disabled=disabled,
            on_change=update_slider,
            label_visibility="collapsed"
        )

    return st.session_state[number_key]

def persistent_widget(widget, *args, key, **kwargs):
    """Keep a non-widget copy of each input for the active session."""
    saved = f"_saved_{key}"
    temporary = f"_widget_{key}"
    if saved in st.session_state:
        st.session_state[temporary] = st.session_state[saved]
        # Avoid conflicting default values on restored widgets.
        # Positional defaults are retained for widget identity.
    def save():
        st.session_state[saved] = st.session_state[temporary]
    result = widget(*args, key=temporary, on_change=save, **kwargs)
    st.session_state[saved] = result
    return result
