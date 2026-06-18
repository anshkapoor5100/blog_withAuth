import requests
import streamlit as st


DEFAULT_API_URL = "http://127.0.0.1:8000"


st.set_page_config(page_title="Ansh Blog", page_icon=":memo:", layout="wide")


def init_state():
    st.session_state.setdefault("api_url", DEFAULT_API_URL)
    st.session_state.setdefault("token", None)
    st.session_state.setdefault("current_user", None)


def api_request(method, path, token=None, **kwargs):
    base_url = st.session_state.api_url.rstrip("/")
    headers = kwargs.pop("headers", {})

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method,
            f"{base_url}{path}",
            headers=headers,
            timeout=10,
            **kwargs,
        )
    except requests.RequestException as exc:
        st.error(f"Could not connect to FastAPI server: {exc}")
        return None

    if response.ok:
        if response.content:
            return response.json()
        return {}

    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text

    st.error(f"{response.status_code}: {detail}")
    return None


def login_form():
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", use_container_width=True)

    if submitted:
        result = api_request(
            "POST",
            "/login/",
            json={"email": email, "password": password},
        )
        if result:
            st.session_state.token = result["access_token"]
            st.session_state.current_user = result["user"]
            st.success(f"Logged in as {result['user']['username']}")
            st.rerun()


def signup_form():
    with st.form("signup_form"):
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Create account", use_container_width=True)

    if submitted:
        result = api_request(
            "POST",
            "/signup/",
            json={"username": username, "email": email, "password": password},
        )
        if result:
            st.success("Account created. You can log in now.")


def auth_panel():
    st.sidebar.header("Account")

    if st.session_state.current_user:
        user = st.session_state.current_user
        st.sidebar.write(f"Signed in as **{user['username']}**")
        if st.sidebar.button("Logout", use_container_width=True):
            st.session_state.token = None
            st.session_state.current_user = None
            st.rerun()
        return

    auth_tab, signup_tab = st.sidebar.tabs(["Login", "Sign up"])
    with auth_tab:
        login_form()
    with signup_tab:
        signup_form()


def post_editor():
    if not st.session_state.token:
        st.info("Log in to create, edit, or delete posts.")
        return

    st.subheader("Create Post")
    with st.form("create_post_form"):
        title = st.text_input("Title")
        content = st.text_area("Content", height=180)
        submitted = st.form_submit_button("Publish")

    if submitted:
        result = api_request(
            "POST",
            "/posts/",
            token=st.session_state.token,
            json={"title": title, "content": content},
        )
        if result:
            st.success("Post published.")
            st.rerun()


def render_posts():
    posts = api_request("GET", "/posts/")

    if posts is None:
        return

    if not posts:
        st.info("No posts yet.")
        return

    for post in posts:
        with st.container(border=True):
            st.subheader(post["title"])
            st.caption(f"By {post['author']} - Post #{post['id']}")
            st.write(post["content"])

            if not st.session_state.token:
                continue

            current_user = st.session_state.current_user or {}
            can_manage = current_user.get("username") == post["author"]
            if not can_manage:
                continue

            edit_expander = st.expander("Edit post")
            with edit_expander:
                with st.form(f"edit_post_{post['id']}"):
                    new_title = st.text_input("Title", value=post["title"])
                    new_content = st.text_area(
                        "Content",
                        value=post["content"],
                        height=160,
                    )
                    update_clicked = st.form_submit_button("Update")

                if update_clicked:
                    updated = api_request(
                        "PUT",
                        f"/posts/{post['id']}",
                        token=st.session_state.token,
                        json={"title": new_title, "content": new_content},
                    )
                    if updated:
                        st.success("Post updated.")
                        st.rerun()

                if st.button("Delete", key=f"delete_{post['id']}"):
                    deleted = api_request(
                        "DELETE",
                        f"/posts/{post['id']}",
                        token=st.session_state.token,
                    )
                    if deleted:
                        st.success("Post deleted.")
                        st.rerun()


def main():
    init_state()

    st.sidebar.text_input(
        "FastAPI URL",
        key="api_url",
        help="Run the FastAPI app with: uvicorn main:app --reload",
    )
    auth_panel()

    st.title("Ansh Blog")
    st.caption("Streamlit frontend for your FastAPI blog API")

    left, right = st.columns([1, 2], gap="large")
    with left:
        post_editor()
    with right:
        st.subheader("Posts")
        render_posts()


if __name__ == "__main__":
    main()
